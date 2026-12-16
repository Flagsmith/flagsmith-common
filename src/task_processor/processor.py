import logging
import traceback
import typing
from concurrent.futures import Future, ThreadPoolExecutor, wait
from contextlib import ExitStack
from datetime import datetime, timedelta
from importlib.metadata import version
from threading import Thread

from django.conf import settings
from django.db import close_old_connections, connections
from django.utils import timezone
from opentelemetry import context as otel_context
from opentelemetry import propagate, trace

from task_processor import metrics
from task_processor.exceptions import TaskBackoffError
from task_processor.managers import RecurringTaskManager, TaskManager
from task_processor.models import (
    AbstractBaseTask,
    RecurringTask,
    RecurringTaskRun,
    Task,
    TaskResult,
    TaskRun,
)
from task_processor.task_registry import TaskType, get_task

if typing.TYPE_CHECKING:
    from django.db.models import QuerySet

T = typing.TypeVar("T", bound=AbstractBaseTask)
AnyTaskRun = TaskRun | RecurringTaskRun

logger = logging.getLogger(__name__)

UNREGISTERED_RECURRING_TASK_GRACE_PERIOD = timedelta(minutes=30)
# Shorter than the one minute grace period of the SQL reapers.
LOCK_HEARTBEAT_INTERVAL = timedelta(seconds=30)


def run_tasks(database: str, num_tasks: int = 1) -> list[TaskRun]:
    if num_tasks < 1:
        raise ValueError("Number of tasks to process must be at least one")

    task_manager: TaskManager = Task.objects.db_manager(database)
    task_runs: list[TaskRun] = []
    attempted_task_ids: set[int] = set()
    # Tasks that failed earlier in this batch and were claimed again. They stay
    # locked until the batch ends, so that other tasks get a turn.
    held_tasks: list[Task] = []

    # Claim one task at a time so that each task's `locked_at` is set when it
    # starts running, not when an earlier task in the same batch started.
    try:
        for _ in range(num_tasks):
            tasks = list(task_manager.get_tasks_to_process(1))
            if not tasks:
                break

            task = tasks[0]
            if task.pk in attempted_task_ids:
                held_tasks.append(task)
                continue
            attempted_task_ids.add(task.pk)
            logger.debug(f"Running task id={task.pk} from database '{database}'")

            claimed_at = task.locked_at
            task, task_run, running_future = _run_task(task)
            assert isinstance(task_run, TaskRun)
            task_runs.append(task_run)
            if running_future is not None:
                # The timed-out callable is still running: keep the task locked
                # and record the failure only once it stops, so it never runs
                # twice at once.
                _hold_lock_until_done(
                    running_future,
                    task,
                    task_run,
                    database,
                    Task.objects.using(database).filter(pk=task.pk),
                    claimed_at,
                )
                continue

            # task.run() may have idled the DB connection past the server's
            # session timeout; drop stale connections so the writes below open
            # a fresh one. Closing inside an atomic block would break it.
            if not connections[database].in_atomic_block:
                close_old_connections()

            # Only write the new state if our lock was not reclaimed meanwhile,
            # so that we never clear another worker's lock.
            Task.objects.using(database).filter(
                pk=task.pk, locked_at=claimed_at
            ).update(
                completed=task.completed,
                num_failures=task.num_failures,
                is_locked=task.is_locked,
                locked_at=task.locked_at,
                scheduled_for=task.scheduled_for,
            )
            task_run.save(using=database)
    finally:
        # Release held tasks even if the batch stops on an error.
        for task in held_tasks:
            Task.objects.using(database).filter(
                pk=task.pk, locked_at=task.locked_at
            ).update(is_locked=False, locked_at=None)

    if task_runs:
        logger.debug(
            f"Finished running {len(task_runs)} task(s) from database '{database}'"
        )

    return task_runs


def run_recurring_task(database: str) -> RecurringTaskRun | None:
    # NOTE: We will probably see a lot of delay in the execution of recurring tasks
    # if the tasks take longer then `run_every` to execute. This is not
    # a problem for now, but we should be mindful of this limitation
    task_manager: RecurringTaskManager = RecurringTask.objects.db_manager(database)
    task = task_manager.get_task_to_process()
    if task is None:
        return None

    logger.debug(f"Running recurring task '{task.task_identifier}'")

    task.reconcile_abandoned_run()

    if not task.is_task_registered:
        # This is necessary to ensure that old instances of the task processor,
        # which may still be running during deployment, do not remove tasks added by new instances.
        # Reference: https://github.com/Flagsmith/flagsmith/issues/2551
        task_age = timezone.now() - task.created_at
        if task_age > UNREGISTERED_RECURRING_TASK_GRACE_PERIOD:
            task.delete(using=database)
        return None

    task_run: RecurringTaskRun | None = None
    claimed_at = task.locked_at
    if task.should_execute:
        # Persist the task run before execution so that, if the worker is
        # killed mid-task, we still have a row we can later mark as timed
        # out when the task is unlocked by the timeout-based reaper in
        # `get_recurringtasks_to_process`.
        task_run = RecurringTaskRun(started_at=timezone.now(), task=task)
        task_run.save(using=database)
        task, run, running_future = _run_task(task, task_run=task_run)
        assert run is task_run
        if running_future is not None:
            _hold_lock_until_done(
                running_future,
                task,
                task_run,
                database,
                RecurringTask.objects.using(database).filter(pk=task.pk),
                claimed_at,
            )
            return task_run
        # task.run() may have idled the DB connection past the server's
        # session timeout; drop stale connections so the saves below open
        # a fresh one. See Sentry FLAGSMITH-API-5EM.
        close_old_connections()
    else:
        task.unlock()

    task.save(
        using=database,
        update_fields=[
            "is_locked",
            "locked_at",
            "is_disabled",
            "num_consecutive_failures",
        ],
    )

    if task_run:
        task_run.save(using=database)
        logger.debug(f"Finished running recurring task '{task.task_identifier}'")
        return task_run

    return None


def _hold_lock_until_done(
    future: "Future[None]",
    task: Task | RecurringTask,
    task_run: AnyTaskRun,
    database: str,
    queryset: "QuerySet[Task] | QuerySet[RecurringTask]",
    locked_at: datetime | None,
) -> None:
    # Refresh `locked_at` so the SQL reaper does not free the task while the
    # timed-out callable still runs; if this process dies, the reaper does.
    def _watch() -> None:
        nonlocal locked_at
        try:
            while not wait(
                [future], timeout=LOCK_HEARTBEAT_INTERVAL.total_seconds()
            ).done:
                now = timezone.now()
                try:
                    updated = queryset.filter(locked_at=locked_at).update(locked_at=now)
                except Exception:
                    # Keep refreshing the lock on a new connection while the
                    # callable still runs.
                    logger.exception(
                        "Failed to refresh lock of timed-out task '%s', with id %d",
                        task.task_identifier,
                        task.pk,
                    )
                    connections.close_all()
                    continue
                if not updated:
                    logger.error(
                        "Lost lock of timed-out task '%s', with id %d",
                        task.task_identifier,
                        task.pk,
                    )
                    return
                locked_at = now

            fields: dict[str, typing.Any] = {
                "is_locked": task.is_locked,
                "locked_at": task.locked_at,
            }
            if isinstance(task, Task):
                fields.update(
                    completed=task.completed,
                    num_failures=task.num_failures,
                    scheduled_for=task.scheduled_for,
                )
            elif isinstance(task, RecurringTask):
                fields.update(
                    is_disabled=task.is_disabled,
                    num_consecutive_failures=task.num_consecutive_failures,
                )
            if queryset.filter(locked_at=locked_at).update(**fields):
                task_run.save(using=database)
        except Exception:
            logger.exception(
                "Failed to release lock of timed-out task '%s', with id %d",
                task.task_identifier,
                task.pk,
            )
        finally:
            connections.close_all()

    Thread(target=_watch, daemon=True).start()


def _run_task(
    task: T,
    task_run: AnyTaskRun | None = None,
) -> typing.Tuple[T, AnyTaskRun, "Future[None] | None"]:
    assert settings.TASK_PROCESSOR_MODE, (
        "Attempt to run tasks in a non-task-processor environment"
    )

    ctx = ExitStack()
    timer = metrics.flagsmith_task_processor_task_duration_seconds.time()
    ctx.enter_context(timer)

    task_identifier = task.task_identifier
    registered_task = get_task(task_identifier)

    logger.debug(
        f"Running task {task_identifier} id={task.pk} args={task.args} kwargs={task.kwargs}"
    )
    if task_run is None:
        task_run = task.task_runs.model(started_at=timezone.now(), task=task)  # type: ignore[attr-defined]
    # A failure, unless the task completes
    result: str = TaskResult.FAILURE.value
    executor = None
    future: "Future[None] | None" = None
    running_future: "Future[None] | None" = None

    extracted_ctx = propagate.extract(task.trace_context or {})
    tracer = trace.get_tracer("task_processor", version("flagsmith-common"))
    span = tracer.start_span(task_identifier, context=extracted_ctx)
    otel_token = otel_context.attach(trace.set_span_in_context(span, extracted_ctx))
    # Record the run, end the span and restore the context even when an
    # exception escapes, so the run is counted and later work on this thread
    # doesn't run under this task's span.
    try:
        try:
            # Use explicit executor management to avoid blocking on shutdown
            # when tasks timeout but continue running in worker threads.
            # The default context manager behavior (wait=True) would block
            # the TaskRunner thread indefinitely waiting for stuck workers.
            executor = ThreadPoolExecutor(max_workers=1)
            future = executor.submit(task.run)
            timeout = task.timeout.total_seconds() if task.timeout else None
            future.result(timeout=timeout)  # Wait for completion or timeout

            task_run.result = result = TaskResult.SUCCESS.value
            task_run.finished_at = timezone.now()
            task.mark_success()

            logger.debug(f"Task {task_identifier} id={task.pk} completed")

        except Exception as e:
            # For errors that don't include a default message (e.g., TimeoutError),
            # fall back to using repr.
            err_msg = str(e) or repr(e)

            span.set_status(trace.StatusCode.ERROR, err_msg)
            span.record_exception(e)

            task.mark_failure()
            if future is not None and not future.done():
                running_future = future

            task_run.result = result = TaskResult.FAILURE.value
            task_run.error_details = str(traceback.format_exc())

            logger.error(
                "Failed to execute task '%s', with id %d. Exception: %s",
                task_identifier,
                task.pk,
                err_msg,
                exc_info=True,
            )

            if isinstance(e, TaskBackoffError):
                assert registered_task.task_type == TaskType.STANDARD, (
                    "Attempt to back off a recurring task (currently not supported)"
                )
                if typing.TYPE_CHECKING:
                    assert isinstance(task, Task)
                if task.num_failures <= 3:
                    delay_until = e.delay_until or timezone.now() + timedelta(
                        seconds=settings.TASK_BACKOFF_DEFAULT_DELAY_SECONDS,
                    )
                    task.scheduled_for = delay_until
                    logger.info(
                        "Backoff requested. Task '%s' set to retry at %s",
                        task_identifier,
                        delay_until,
                    )

        finally:
            # Always shutdown the executor without waiting for worker threads.
            # This prevents the TaskRunner thread from blocking indefinitely
            # when a task times out but continues running in a worker thread.
            if executor is not None:
                executor.shutdown(wait=False)

    finally:
        labels = {
            "task_identifier": task_identifier,
            "task_type": registered_task.task_type.value.lower(),
            "result": result.lower(),
        }

        timer.labels(**labels)  # type: ignore[no-untyped-call]
        ctx.close()

        metrics.flagsmith_task_processor_finished_tasks_total.labels(**labels).inc()

        span.set_attributes(labels)
        span.end()
        otel_context.detach(otel_token)

    return task, task_run, running_future
