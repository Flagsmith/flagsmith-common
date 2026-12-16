import logging
import time
import typing
import uuid
from datetime import datetime, timedelta
from threading import Event, Thread

import pytest
from django.core.cache import cache
from django.utils import timezone
from freezegun import freeze_time
from opentelemetry import trace
from opentelemetry.sdk.trace.export.in_memory_span_exporter import (
    InMemorySpanExporter,
)
from opentelemetry.trace import StatusCode
from pytest_django.fixtures import SettingsWrapper
from pytest_mock import MockerFixture

from common.test_tools.types import AssertMetricFixture, RunTasksFixture
from task_processor import processor
from task_processor.decorators import (
    TaskHandler,
    register_recurring_task,
    register_task_handler,
)
from task_processor.exceptions import TaskAbandonedError, TaskBackoffError
from task_processor.models import (
    RecurringTask,
    RecurringTaskRun,
    Task,
    TaskPriority,
    TaskResult,
    TaskRun,
)
from task_processor.processor import (
    UNREGISTERED_RECURRING_TASK_GRACE_PERIOD,
    run_recurring_task,
    run_tasks,
)
from task_processor.task_registry import initialise, registered_tasks

DEFAULT_CACHE_KEY = "foo"
DEFAULT_CACHE_VALUE = "bar"


@pytest.fixture(autouse=True)
def reset_cache() -> None:
    cache.clear()


@pytest.fixture
def dummy_task(db: None) -> TaskHandler[[str, str]]:
    @register_task_handler()
    def _dummy_task(
        key: str = DEFAULT_CACHE_KEY,
        value: str = DEFAULT_CACHE_VALUE,
    ) -> None:
        """function used to test that task is being run successfully"""
        cache.set(key, value)

    return _dummy_task


@pytest.fixture
def raise_exception_task(db: None) -> TaskHandler[[str]]:
    @register_task_handler()
    def _raise_exception_task(msg: str) -> None:
        raise Exception(msg)

    return _raise_exception_task


@pytest.fixture
def sleep_task(db: None) -> TaskHandler[[int]]:
    @register_task_handler()
    def _sleep_task(seconds: int) -> None:
        time.sleep(seconds)

    return _sleep_task


@pytest.mark.multi_database
@pytest.mark.task_processor_mode
def test_run_task__success__creates_task_run_object(
    current_database: str,
    dummy_task: TaskHandler[[str, str]],
) -> None:
    # Given
    task = Task.create(dummy_task.task_identifier, scheduled_for=timezone.now())
    task.save(using=current_database)

    # When
    task_runs = run_tasks(current_database)

    # Then
    assert cache.get(DEFAULT_CACHE_KEY)

    assert (
        len(task_runs)
        == TaskRun.objects.using(current_database).filter(task=task).count()
        == 1
    )
    task_run = task_runs[0]
    assert task_run.result == TaskResult.SUCCESS.value
    assert task_run.started_at
    assert task_run.finished_at
    assert task_run.error_details is None

    task.refresh_from_db(using=current_database)
    assert task.completed


@pytest.mark.multi_database
@pytest.mark.task_processor_mode
def test_run_task__timeout__kills_task(
    caplog: pytest.LogCaptureFixture,
    current_database: str,
    sleep_task: TaskHandler[[int]],
) -> None:
    # Given
    task = Task.create(
        sleep_task.task_identifier,
        scheduled_for=timezone.now(),
        args=(10,),  # Sleep for 10 seconds
        timeout=timedelta(microseconds=1),
    )
    task.save(using=current_database)

    # When
    start_time = time.time()
    task_runs = run_tasks(current_database)
    elapsed_time = time.time() - start_time

    # Then - the function should return quickly (within ~2 seconds)
    # Not block for 10 seconds waiting for the worker thread
    assert elapsed_time < 2.0, (
        f"run_tasks blocked for {elapsed_time:.2f} seconds, "
        "indicating it's waiting for the worker thread to finish"
    )

    assert len(task_runs) == 1
    task_run = task_runs[0]
    assert task_run.result == TaskResult.FAILURE.value
    assert task_run.started_at
    assert task_run.finished_at is None
    assert task_run.error_details
    assert "TimeoutError" in task_run.error_details

    task.refresh_from_db(using=current_database)

    assert task.completed is False
    assert task.is_locked is True

    assert len(caplog.records) == 1
    assert caplog.records[0].message == (
        f"Failed to execute task '{task.task_identifier}', with id {task.id}. Exception: TimeoutError()"
    )


@pytest.mark.multi_database
@pytest.mark.task_processor_mode
def test_run_task__locked_task_after_timeout__runs_task(
    current_database: str,
    dummy_task: TaskHandler[[str, str]],
) -> None:
    # Given - a task left locked by a worker that died after claiming it
    task = Task.create(dummy_task.task_identifier, scheduled_for=timezone.now())
    task.is_locked = True
    task.locked_at = timezone.now() - timedelta(hours=1)
    task.save(using=current_database)

    # When
    task_runs = run_tasks(current_database)

    # Then
    assert cache.get(DEFAULT_CACHE_KEY) == DEFAULT_CACHE_VALUE
    assert len(task_runs) == 1
    assert task_runs[0].result == TaskResult.SUCCESS.value

    abandoned_run = (
        TaskRun.objects.using(current_database)
        .filter(task=task)
        .exclude(pk=task_runs[0].pk)
        .get()
    )
    assert abandoned_run.result == TaskResult.FAILURE.value
    assert abandoned_run.error_details
    assert TaskAbandonedError.__name__ in abandoned_run.error_details

    task.refresh_from_db(using=current_database)
    assert task.completed is True
    assert task.num_failures == 1
    assert task.is_locked is False
    assert task.locked_at is None


@pytest.mark.multi_database(transaction=True)
@pytest.mark.task_processor_mode
def test_run_recurring_task__timeout__kills_task(
    caplog: pytest.LogCaptureFixture,
    current_database: str,
    settings: SettingsWrapper,
) -> None:
    # Given
    @register_recurring_task(
        run_every=timedelta(seconds=1), timeout=timedelta(microseconds=1)
    )
    def _dummy_recurring_task() -> None:
        time.sleep(10)  # Sleep for 10 seconds

    initialise()

    task = RecurringTask.objects.using(current_database).get(
        task_identifier="test_unit_task_processor_processor._dummy_recurring_task",
    )

    # When
    start_time = time.time()
    task_run = run_recurring_task(current_database)
    elapsed_time = time.time() - start_time

    # Then - the function should return quickly (within ~2 seconds)
    # Not block for 10 seconds waiting for the worker thread
    assert elapsed_time < 2.0, (
        f"run_recurring_task blocked for {elapsed_time:.2f} seconds, "
        "indicating it's waiting for the worker thread to finish"
    )

    assert task_run is not None
    assert (
        RecurringTaskRun.objects.using(current_database).filter(task=task).count() == 1
    )
    assert task_run.result == TaskResult.FAILURE.value
    assert task_run.started_at
    assert task_run.finished_at is None
    assert task_run.error_details
    assert "TimeoutError" in task_run.error_details

    task.refresh_from_db(using=current_database)

    assert task.locked_at is not None
    assert task.is_locked is True

    assert len(caplog.records) == 1
    assert caplog.records[0].message == (
        f"Failed to execute task '{task.task_identifier}', with id {task.id}. Exception: TimeoutError()"
    )


@pytest.mark.multi_database(transaction=True)
@pytest.mark.task_processor_mode
def test_run_recurring_task__success__creates_recurring_task_run_object(
    current_database: str,
    settings: SettingsWrapper,
) -> None:
    # Given
    @register_recurring_task(run_every=timedelta(seconds=1))
    def _dummy_recurring_task() -> None:
        cache.set(DEFAULT_CACHE_KEY, DEFAULT_CACHE_VALUE)

    initialise()

    task = RecurringTask.objects.using(current_database).get(
        task_identifier="test_unit_task_processor_processor._dummy_recurring_task",
    )
    # When
    task_run = run_recurring_task(current_database)

    # Then
    assert cache.get(DEFAULT_CACHE_KEY)

    assert task_run is not None
    assert (
        RecurringTaskRun.objects.using(current_database).filter(task=task).count() == 1
    )
    assert task_run.result == TaskResult.SUCCESS.value
    assert task_run.started_at
    assert task_run.finished_at
    assert task_run.error_details is None


@pytest.mark.multi_database(transaction=True)
@pytest.mark.task_processor_mode
def test_run_recurring_task__locked_task_after_timeout__runs_task(
    current_database: str,
    settings: SettingsWrapper,
) -> None:
    # Given
    @register_recurring_task(run_every=timedelta(hours=1))
    def _dummy_recurring_task() -> None:
        cache.set(DEFAULT_CACHE_KEY, DEFAULT_CACHE_VALUE)

    initialise()

    task = RecurringTask.objects.using(current_database).get(
        task_identifier="test_unit_task_processor_processor._dummy_recurring_task",
    )
    task.is_locked = True
    task.locked_at = timezone.now() - timedelta(hours=1)
    task.save(using=current_database)

    # When
    assert cache.get(DEFAULT_CACHE_KEY) is None
    task_run = run_recurring_task(current_database)

    # Then
    assert cache.get(DEFAULT_CACHE_KEY) == DEFAULT_CACHE_VALUE

    assert task_run is not None
    assert (
        RecurringTaskRun.objects.using(current_database).filter(task=task).count() == 1
    )
    assert task_run.result == TaskResult.SUCCESS.value
    assert task_run.started_at
    assert task_run.finished_at
    assert task_run.error_details is None

    # And the task is no longer locked
    task.refresh_from_db(using=current_database)
    assert task.is_locked is False
    assert task.locked_at is None


@pytest.mark.multi_database(transaction=True)
@pytest.mark.task_processor_mode
def test_run_recurring_task__locked_task_within_timeout__not_picked(
    current_database: str,
) -> None:
    # Given - a task locked by a worker that is still within the default
    # 30 minute timeout
    @register_recurring_task(run_every=timedelta(minutes=5))
    def _dummy_recurring_task() -> None:
        cache.set(DEFAULT_CACHE_KEY, DEFAULT_CACHE_VALUE)

    initialise()

    task = RecurringTask.objects.using(current_database).get(
        task_identifier="test_unit_task_processor_processor._dummy_recurring_task",
    )
    live_run = RecurringTaskRun.objects.using(current_database).create(
        task=task,
        started_at=timezone.now() - timedelta(minutes=29, seconds=30),
    )
    locked_at = timezone.now() - timedelta(minutes=29, seconds=30)
    task.is_locked = True
    task.locked_at = locked_at
    task.save(using=current_database)

    # When
    task_run = run_recurring_task(current_database)

    # Then
    assert task_run is None
    assert cache.get(DEFAULT_CACHE_KEY) is None

    live_run.refresh_from_db(using=current_database)
    assert live_run.result is None

    task.refresh_from_db(using=current_database)
    assert task.is_locked is True
    assert task.locked_at == locked_at


@pytest.mark.multi_database(transaction=True)
@pytest.mark.task_processor_mode
def test_run_recurring_task__abandoned_run__reconciled_as_failure(
    current_database: str,
) -> None:
    # Given - a recurring task with a stale lock and a pre-saved
    # RecurringTaskRun row that a previous worker left behind when it
    # died mid-task (result/finished_at still null).
    @register_recurring_task(run_every=timedelta(seconds=1))
    def _dummy_recurring_task() -> None:
        pass

    initialise()

    task = RecurringTask.objects.using(current_database).get(
        task_identifier="test_unit_task_processor_processor._dummy_recurring_task",
    )
    abandoned_run = RecurringTaskRun.objects.using(current_database).create(
        task=task,
        started_at=timezone.now() - timedelta(hours=1),
    )
    task.is_locked = True
    task.locked_at = timezone.now() - timedelta(hours=1)
    task.save(using=current_database)

    # When
    run_recurring_task(current_database)

    # Then - the abandoned row is marked as FAILURE with a distinguishing
    # error message
    abandoned_run.refresh_from_db(using=current_database)
    assert abandoned_run.result == TaskResult.FAILURE.value
    assert abandoned_run.finished_at is not None
    assert abandoned_run.error_details is not None
    assert TaskAbandonedError.__name__ in abandoned_run.error_details


@pytest.mark.multi_database(transaction=True)
@pytest.mark.task_processor_mode
def test_run_recurring_task__multiple_runs__executes_expected_times(
    current_database: str,
    settings: SettingsWrapper,
) -> None:
    # Given
    @register_recurring_task(run_every=timedelta(milliseconds=200))
    def _dummy_recurring_task() -> None:
        val = cache.get(DEFAULT_CACHE_KEY, 0) + 1
        cache.set(DEFAULT_CACHE_KEY, val)

    initialise()

    task = RecurringTask.objects.using(current_database).get(
        task_identifier="test_unit_task_processor_processor._dummy_recurring_task",
    )

    # When
    first_task_run = run_recurring_task(current_database)

    # run the process again before the task is scheduled to run again to ensure
    # that tasks are unlocked when they are picked up by the task processor but
    # not executed.
    no_task_run = run_recurring_task(current_database)

    time.sleep(0.3)

    second_task_run = run_recurring_task(current_database)

    # Then
    assert first_task_run is not None
    assert no_task_run is None
    assert second_task_run is not None

    # we should still only have 2 organisations, despite executing the
    # `run_recurring_task` function 3 times.
    assert cache.get(DEFAULT_CACHE_KEY) == 2

    assert (
        RecurringTaskRun.objects.using(current_database).filter(task=task).count() == 2
    )
    for task_run in (first_task_run, second_task_run):
        assert task_run.result == TaskResult.SUCCESS.value
        assert task_run.started_at
        assert task_run.finished_at
        assert task_run.error_details is None


@pytest.mark.multi_database(transaction=True)
@pytest.mark.task_processor_mode
def test_run_recurring_task__multiple_tasks__loops_over_all(
    current_database: str,
    settings: SettingsWrapper,
) -> None:
    # Given, Three recurring tasks
    @register_recurring_task(run_every=timedelta(hours=1))
    def _dummy_recurring_task_1() -> None:
        pass

    @register_recurring_task(run_every=timedelta(hours=1))
    def _dummy_recurring_task_2() -> None:
        pass

    @register_recurring_task(run_every=timedelta(hours=1))
    def _dummy_recurring_task_3() -> None:
        pass

    initialise()

    # When, we call run_recurring_task in a loop few times
    for _ in range(4):
        run_recurring_task(current_database)

    # Then - we should have exactly one RecurringTaskRun for each task
    for i in range(1, 4):
        task_identifier = (
            f"test_unit_task_processor_processor._dummy_recurring_task_{i}"
        )
        assert (
            RecurringTaskRun.objects.using(current_database)
            .filter(task__task_identifier=task_identifier)
            .count()
            == 1
        )


@pytest.mark.multi_database(transaction=True)
@pytest.mark.task_processor_mode
def test_run_recurring_task__called_before_interval__executes_only_once(
    current_database: str,
    settings: SettingsWrapper,
) -> None:
    # Given
    @register_recurring_task(run_every=timedelta(milliseconds=200))
    def _dummy_recurring_task() -> None:
        val = cache.get(DEFAULT_CACHE_KEY, 0) + 1
        cache.set(DEFAULT_CACHE_KEY, val)

    initialise()

    task = RecurringTask.objects.using(current_database).get(
        task_identifier="test_unit_task_processor_processor._dummy_recurring_task",
    )

    # When - we call run_recurring_task twice
    run_recurring_task(current_database)
    run_recurring_task(current_database)

    # Then - we expect the task to have been run once

    assert cache.get(DEFAULT_CACHE_KEY) == 1

    assert (
        RecurringTaskRun.objects.using(current_database).filter(task=task).count() == 1
    )


@pytest.mark.multi_database
@pytest.mark.task_processor_mode
def test_run_recurring_task__unregistered_new_task__does_nothing(
    current_database: str,
    settings: SettingsWrapper,
) -> None:
    # Given
    task_identifier = "test_unit_task_processor_processor._a_task"

    @register_recurring_task(run_every=timedelta(milliseconds=100))
    def _a_task() -> None:
        pass

    initialise()

    # now - remove the task from the registry
    from task_processor.task_registry import registered_tasks

    registered_tasks.pop(task_identifier)

    # When
    task_run = run_recurring_task(current_database)

    # Then
    assert task_run is None
    assert (
        RecurringTask.objects.using(current_database)
        .filter(task_identifier=task_identifier)
        .exists()
    )


@pytest.mark.multi_database
@pytest.mark.task_processor_mode
def test_run_recurring_task__unregistered_old_task__deletes_task(
    current_database: str,
    settings: SettingsWrapper,
) -> None:
    # Given
    task_processor_logger = logging.getLogger("task_processor")
    task_processor_logger.propagate = True

    task_identifier = "test_unit_task_processor_processor._a_task"

    with freeze_time(timezone.now() - UNREGISTERED_RECURRING_TASK_GRACE_PERIOD):

        @register_recurring_task(run_every=timedelta(milliseconds=100))
        def _a_task() -> None:
            pass

        initialise()

    # now - remove the task from the registry
    registered_tasks.pop(task_identifier)

    # When
    task_run = run_recurring_task(current_database)

    # Then
    assert task_run is None
    assert not (
        RecurringTask.objects.using(current_database)
        .filter(task_identifier=task_identifier)
        .exists()
    )


@pytest.mark.multi_database
@pytest.mark.task_processor_mode
def test_run_tasks__failed_task__not_retried_in_same_batch(
    current_database: str,
    raise_exception_task: TaskHandler[[str]],
    dummy_task: TaskHandler[[str, str]],
) -> None:
    # Given
    failing_task = Task.create(
        raise_exception_task.task_identifier,
        args=("Error!",),
        scheduled_for=timezone.now(),
        priority=TaskPriority.HIGHEST,
    )
    failing_task.save(using=current_database)
    other_task = Task.create(
        dummy_task.task_identifier,
        scheduled_for=timezone.now(),
        priority=TaskPriority.LOWER,
    )
    other_task.save(using=current_database)

    # When
    task_runs = run_tasks(current_database, num_tasks=3)

    # Then
    assert [task_run.task_id for task_run in task_runs] == [
        failing_task.pk,
        other_task.pk,
    ]
    assert cache.get(DEFAULT_CACHE_KEY) == DEFAULT_CACHE_VALUE

    failing_task.refresh_from_db(using=current_database)
    assert failing_task.num_failures == 1
    assert failing_task.is_locked is False
    assert failing_task.locked_at is None


@pytest.mark.multi_database
@pytest.mark.task_processor_mode
def test_run_tasks__error_after_task_held__releases_held_task(
    current_database: str,
    mocker: MockerFixture,
    raise_exception_task: TaskHandler[[str]],
    dummy_task: TaskHandler[[str, str]],
) -> None:
    # Given
    failing_task = Task.create(
        raise_exception_task.task_identifier,
        args=("Error!",),
        scheduled_for=timezone.now(),
        priority=TaskPriority.HIGHEST,
    )
    failing_task.save(using=current_database)
    other_task = Task.create(
        dummy_task.task_identifier,
        scheduled_for=timezone.now(),
        priority=TaskPriority.LOWER,
    )
    other_task.save(using=current_database)

    real_run_task = processor._run_task
    run_task_calls = 0

    def _run_task_then_fail(*args: typing.Any, **kwargs: typing.Any) -> typing.Any:
        nonlocal run_task_calls
        run_task_calls += 1
        if run_task_calls > 1:
            raise RuntimeError("database error")
        return real_run_task(*args, **kwargs)

    mocker.patch.object(processor, "_run_task", side_effect=_run_task_then_fail)

    # When
    with pytest.raises(RuntimeError):
        run_tasks(current_database, num_tasks=3)

    # Then
    failing_task.refresh_from_db(using=current_database)
    assert failing_task.num_failures == 1
    assert failing_task.is_locked is False
    assert failing_task.locked_at is None


@pytest.mark.multi_database
@pytest.mark.task_processor_mode
def test_run_task__failure__creates_task_run_object(
    caplog: pytest.LogCaptureFixture,
    current_database: str,
    raise_exception_task: TaskHandler[[str]],
) -> None:
    # Given
    caplog.set_level(logging.DEBUG)
    msg = "Error!"
    task = Task.create(
        raise_exception_task.task_identifier, args=(msg,), scheduled_for=timezone.now()
    )
    task.save(using=current_database)

    # When
    task_runs = run_tasks(current_database)

    # Then
    assert (
        len(task_runs)
        == TaskRun.objects.using(current_database).filter(task=task).count()
        == 1
    )
    task_run = task_runs[0]
    assert task_run.result == TaskResult.FAILURE.value
    assert task_run.started_at
    assert task_run.finished_at is None
    assert task_run.error_details is not None

    task.refresh_from_db(using=current_database)
    assert not task.completed

    logs = [(record.levelno, record.message) for record in caplog.records]
    assert logs == [
        (
            logging.DEBUG,
            f"Running task id={task.id} from database '{current_database}'",
        ),
        (
            logging.DEBUG,
            f"Running task {task.task_identifier} id={task.id} args=('{msg}',) kwargs={{}}",
        ),
        (
            logging.ERROR,
            f"Failed to execute task '{task.task_identifier}', with id {task.id}. Exception: {msg}",
        ),
        (
            logging.DEBUG,
            f"Finished running 1 task(s) from database '{current_database}'",
        ),
    ]


@pytest.mark.multi_database
@pytest.mark.task_processor_mode
def test_run_task__failed_task__runs_again(
    current_database: str,
    raise_exception_task: TaskHandler[[str]],
) -> None:
    # Given
    task = Task.create(
        raise_exception_task.task_identifier, scheduled_for=timezone.now()
    )
    task.save(using=current_database)

    # When
    first_task_runs = run_tasks(current_database)

    # Now, let's run the task again
    second_task_runs = run_tasks(current_database)

    # Then
    task_runs = first_task_runs + second_task_runs
    assert (
        len(task_runs)
        == TaskRun.objects.using(current_database).filter(task=task).count()
        == 2
    )

    for task_run in task_runs:
        assert task_run.result == TaskResult.FAILURE.value
        assert task_run.started_at
        assert task_run.finished_at is None
        assert task_run.error_details is not None

    task.refresh_from_db(using=current_database)
    assert task.completed is False
    assert task.is_locked is False


@pytest.mark.multi_database(transaction=True)
@pytest.mark.task_processor_mode
def test_run_recurring_task__failure__creates_recurring_task_run_object(
    current_database: str,
) -> None:
    # Given
    task_identifier = "test_unit_task_processor_processor._raise_exception"

    @register_recurring_task(run_every=timedelta(seconds=1))
    def _raise_exception(organisation_name: str) -> None:
        raise RuntimeError("test exception")

    initialise()

    task = RecurringTask.objects.get(task_identifier=task_identifier)

    # When
    task_run = run_recurring_task(current_database)

    # Then
    assert task_run is not None
    assert RecurringTaskRun.objects.filter(task=task).count() == 1
    assert task_run.result == TaskResult.FAILURE.value
    assert task_run.started_at
    assert task_run.finished_at is None
    assert task_run.error_details is not None


@pytest.mark.multi_database
@pytest.mark.task_processor_mode
def test_run_recurring_task__disabled_task__not_picked_up(
    current_database: str,
) -> None:
    # Given
    @register_recurring_task(run_every=timedelta(seconds=1))
    def _dummy_recurring_task() -> None: ...

    initialise()

    task = RecurringTask.objects.using(current_database).get(
        task_identifier="test_unit_task_processor_processor._dummy_recurring_task",
    )
    task.is_disabled = True
    task.save(using=current_database)

    # When
    task_run = run_recurring_task(current_database)

    # Then
    assert task_run is None
    assert (
        RecurringTaskRun.objects.using(current_database).filter(task=task).count() == 0
    )


@pytest.mark.multi_database(transaction=True)
@pytest.mark.task_processor_mode
def test_run_recurring_task__four_consecutive_failures__auto_disables(
    current_database: str,
) -> None:
    # Given - a task that always fails
    task_identifier = "test_unit_task_processor_processor._auto_disable_raise_exception"

    @register_recurring_task(run_every=timedelta(seconds=1))
    def _auto_disable_raise_exception() -> None:
        raise RuntimeError("test exception")

    initialise()

    task = RecurringTask.objects.using(current_database).get(
        task_identifier=task_identifier,
    )

    # When - we run the failing task 4 times
    for _ in range(RecurringTask.MAX_CONSECUTIVE_FAILURES):
        run_recurring_task(current_database)

    # Then - the task is disabled and the counter reflects every failure
    task.refresh_from_db(using=current_database)
    assert task.is_disabled is True
    assert task.num_consecutive_failures == RecurringTask.MAX_CONSECUTIVE_FAILURES
    assert (
        RecurringTaskRun.objects.using(current_database).filter(task=task).count()
        == RecurringTask.MAX_CONSECUTIVE_FAILURES
    )

    # And a subsequent pickup attempt is skipped at the SQL layer
    assert run_recurring_task(current_database) is None
    assert (
        RecurringTaskRun.objects.using(current_database).filter(task=task).count()
        == RecurringTask.MAX_CONSECUTIVE_FAILURES
    )


@pytest.mark.multi_database(transaction=True)
@pytest.mark.task_processor_mode
def test_run_recurring_task__success__resets_consecutive_failures(
    current_database: str,
) -> None:
    # Given - a registered task with prior failures recorded on the row
    @register_recurring_task(run_every=timedelta(seconds=1))
    def _dummy_recurring_task() -> None:
        cache.set(DEFAULT_CACHE_KEY, DEFAULT_CACHE_VALUE)

    initialise()

    task = RecurringTask.objects.using(current_database).get(
        task_identifier="test_unit_task_processor_processor._dummy_recurring_task",
    )
    task.num_consecutive_failures = 2
    task.save(using=current_database)

    # When - the task runs successfully
    task_run = run_recurring_task(current_database)

    # Then - the failure counter is cleared and the task stays enabled
    assert task_run is not None
    assert task_run.result == TaskResult.SUCCESS.value

    task.refresh_from_db(using=current_database)
    assert task.num_consecutive_failures == 0
    assert task.is_disabled is False


@pytest.mark.multi_database
@pytest.mark.task_processor_mode
def test_run_task__no_tasks__does_nothing(current_database: str) -> None:
    # Given - no tasks
    pass

    # When
    result = run_tasks(current_database)

    # Then
    assert result == []
    assert not TaskRun.objects.using(current_database).exists()


@pytest.mark.multi_database
@pytest.mark.task_processor_mode
def test_run_recurring_task__no_tasks__does_nothing(current_database: str) -> None:
    # Given - no recurring tasks
    pass

    # When
    task_run = run_recurring_task(current_database)

    # Then
    assert task_run is None
    assert not RecurringTaskRun.objects.using(current_database).exists()


@pytest.mark.multi_database(transaction=True)
@pytest.mark.task_processor_mode
def test_run_task__multiple_priorities__runs_in_correct_order(
    current_database: str,
    dummy_task: TaskHandler[[str, str]],
) -> None:
    # Given
    # 2 tasks
    task_1 = Task.create(
        dummy_task.task_identifier,
        scheduled_for=timezone.now(),
        args=("task 1 organisation",),
        priority=TaskPriority.HIGH,
    )
    task_1.save(using=current_database)

    task_2 = Task.create(
        dummy_task.task_identifier,
        scheduled_for=timezone.now(),
        args=("task 2 organisation",),
        priority=TaskPriority.HIGH,
    )
    task_2.save(using=current_database)

    task_3 = Task.create(
        dummy_task.task_identifier,
        scheduled_for=timezone.now(),
        args=("task 3 organisation",),
        priority=TaskPriority.HIGHEST,
    )
    task_3.save(using=current_database)

    # When
    task_runs_1 = run_tasks(current_database)
    task_runs_2 = run_tasks(current_database)
    task_runs_3 = run_tasks(current_database)

    # Then
    assert task_runs_1[0].task == task_3
    assert task_runs_2[0].task == task_1
    assert task_runs_3[0].task == task_2


@pytest.mark.parametrize(
    "exception, expected_scheduled_for",
    [
        (TaskBackoffError(), datetime.fromisoformat("2023-12-08T06:05:57+00:00")),
        (
            TaskBackoffError(
                delay_until=datetime.fromisoformat("2023-12-08T06:15:52+00:00")
            ),
            datetime.fromisoformat("2023-12-08T06:15:52+00:00"),
        ),
    ],
)
@pytest.mark.freeze_time("2023-12-08T06:05:47+00:00")
@pytest.mark.multi_database
@pytest.mark.task_processor_mode
def test_run_task__backoff__persists_expected(
    exception: TaskBackoffError,
    expected_scheduled_for: datetime,
    current_database: str,
    settings: SettingsWrapper,
    caplog: pytest.LogCaptureFixture,
) -> None:
    # Given
    settings.TASK_BACKOFF_DEFAULT_DELAY_SECONDS = 10

    @register_task_handler()
    def backoff_task() -> None:
        raise exception

    task = Task.create(
        backoff_task.task_identifier,
        scheduled_for=timezone.now(),
        args=(),
        priority=TaskPriority.HIGH,
    )
    task.save(using=current_database)

    caplog.set_level(logging.INFO)
    expected_log_message = f"Backoff requested. Task '{backoff_task.task_identifier}' set to retry at {expected_scheduled_for}"

    # When
    run_tasks(current_database)

    # Then
    assert [
        record.message for record in caplog.records if record.levelno == logging.INFO
    ] == [expected_log_message]
    task.refresh_from_db(using=current_database)
    assert task.scheduled_for == expected_scheduled_for


@pytest.mark.multi_database
@pytest.mark.task_processor_mode
def test_run_task__backoff_recurring__raises_expected(
    current_database: str,
) -> None:
    # Given
    @register_recurring_task(run_every=timedelta(seconds=1))
    def backoff_task() -> None:
        raise TaskBackoffError()

    initialise()

    # When / Then
    with pytest.raises(AssertionError) as exc_info:
        run_recurring_task(current_database)

    assert (
        str(exc_info.value)
        == "Attempt to back off a recurring task (currently not supported)"
    )


@pytest.mark.multi_database
@pytest.mark.task_processor_mode
def test_run_task__exception_escapes__records_run_ends_span_and_restores_context(
    current_database: str,
    span_exporter: InMemorySpanExporter,
    assert_metric: AssertMetricFixture,
) -> None:
    # Given
    @register_recurring_task(run_every=timedelta(seconds=1))
    def backoff_task() -> None:
        raise TaskBackoffError()

    initialise()
    current_span = trace.get_current_span()

    # When
    with pytest.raises(AssertionError):
        run_recurring_task(current_database)

    # Then
    assert trace.get_current_span() is current_span
    assert [
        span.name
        for span in span_exporter.get_finished_spans()
        if span.name.endswith(".backoff_task")
    ] == ["test_unit_task_processor_processor.backoff_task"]
    labels = {
        "task_identifier": "test_unit_task_processor_processor.backoff_task",
        "task_type": "recurring",
        "result": "failure",
    }
    assert_metric(
        name="flagsmith_task_processor_finished_tasks_total",
        value=1.0,
        labels=labels,
    )
    assert_metric(
        name="flagsmith_task_processor_task_duration_seconds_count",
        value=1.0,
        labels=labels,
    )


@pytest.mark.multi_database
@pytest.mark.task_processor_mode
def test_run_task__backoff_max_num_failures__noop(
    current_database: str,
    caplog: pytest.LogCaptureFixture,
) -> None:
    # Given
    @register_task_handler()
    def backoff_task() -> None:
        raise TaskBackoffError()

    expected_scheduled_for = timezone.now()
    task = Task.create(
        backoff_task.task_identifier,
        scheduled_for=expected_scheduled_for,
        args=(),
        priority=TaskPriority.HIGH,
    )
    task.num_failures = 4
    task.save(using=current_database)

    caplog.set_level(logging.INFO)

    # When
    run_tasks(current_database)

    # Then
    task.refresh_from_db(using=current_database)
    assert task.scheduled_for == expected_scheduled_for
    assert not [record for record in caplog.records if record.levelno == logging.INFO]


@pytest.mark.multi_database
def test_run_tasks__not_in_task_processor_mode__fails(
    current_database: str,
    dummy_task: TaskHandler[[str, str]],
) -> None:
    # Given
    Task.create(
        dummy_task.task_identifier,
        scheduled_for=timezone.now(),
        args=("arg1", "arg2"),
    ).save(using=current_database)

    # When / Then
    with pytest.raises(AssertionError):
        run_tasks(current_database)


@pytest.mark.multi_database(transaction=True)
@pytest.mark.task_processor_mode
def test_run_tasks__tasks_executed__expected_metrics(
    assert_metric: AssertMetricFixture,
    current_database: str,
    dummy_task: TaskHandler[[str, str]],
    raise_exception_task: TaskHandler[[str]],
    settings: SettingsWrapper,
) -> None:
    # Given
    @register_recurring_task(run_every=timedelta(milliseconds=200))
    def _fake_recurring_task() -> None:
        pass

    initialise()

    dummy_task_identifier = dummy_task.task_identifier
    raise_exception_task_identifier = raise_exception_task.task_identifier
    recurring_task_identifier = (
        RecurringTask.objects.using(current_database)
        .latest("created_at")
        .task_identifier
    )

    Task.create(
        dummy_task_identifier,
        scheduled_for=timezone.now(),
        args=("arg1", "arg2"),
    ).save(using=current_database)
    Task.create(
        raise_exception_task_identifier,
        scheduled_for=timezone.now(),
        args=("arg1",),
    ).save(using=current_database)

    # When
    run_tasks(current_database, 2)
    run_recurring_task(current_database)

    # Then
    assert_metric(
        name="flagsmith_task_processor_finished_tasks_total",
        value=1.0,
        labels={
            "task_identifier": dummy_task_identifier,
            "task_type": "standard",
            "result": "success",
        },
    )
    assert_metric(
        name="flagsmith_task_processor_finished_tasks_total",
        value=1.0,
        labels={
            "task_identifier": raise_exception_task_identifier,
            "task_type": "standard",
            "result": "failure",
        },
    )
    assert_metric(
        name="flagsmith_task_processor_finished_tasks_total",
        value=1.0,
        labels={
            "task_identifier": recurring_task_identifier,
            "task_type": "recurring",
            "result": "success",
        },
    )
    assert_metric(
        name="flagsmith_task_processor_task_duration_seconds_count",
        value=1.0,
        labels={
            "task_identifier": dummy_task_identifier,
            "task_type": "standard",
            "result": "success",
        },
    )
    assert_metric(
        name="flagsmith_task_processor_task_duration_seconds_count",
        value=1.0,
        labels={
            "task_identifier": raise_exception_task_identifier,
            "task_type": "standard",
            "result": "failure",
        },
    )
    assert_metric(
        name="flagsmith_task_processor_task_duration_seconds_count",
        value=1.0,
        labels={
            "task_identifier": recurring_task_identifier,
            "task_type": "recurring",
            "result": "success",
        },
    )


@pytest.mark.multi_database(transaction=True)
@pytest.mark.task_processor_mode
def test_run_tasks__locked_task__skips_locked(
    current_database: str,
    dummy_task: TaskHandler[[str, str]],
    sleep_task: TaskHandler[[int]],
) -> None:
    """
    This test verifies that tasks are locked while being executed, and hence
    new task runners are not able to pick up 'in progress' tasks.
    """
    # Given
    # 2 tasks
    # One which is configured to just sleep for 3 seconds, to simulate a task
    # being held for a short period of time
    task_1 = Task.create(
        sleep_task.task_identifier, scheduled_for=timezone.now(), args=(3,)
    )
    task_1.save(using=current_database)

    # and another which should create an organisation
    task_2 = Task.create(
        dummy_task.task_identifier,
        scheduled_for=timezone.now(),
        args=("task 2 organisation",),
    )
    task_2.save(using=current_database)

    # When
    # we spawn a new thread to run the first task (configured to just sleep)
    task_runner_thread = Thread(target=run_tasks, args=(current_database,))
    task_runner_thread.start()

    # and subsequently attempt to run another task in the main thread
    time.sleep(1)  # wait for the thread to start and hold the task
    task_runs = run_tasks(current_database)

    # Then
    # the second task is run while the 1st task is held
    assert task_runs[0].task == task_2

    task_runner_thread.join()


@pytest.mark.multi_database
@pytest.mark.task_processor_mode
def test_run_tasks__multiple_tasks__runs_all(
    current_database: str,
    dummy_task: TaskHandler[[str, str]],
) -> None:
    # Given
    num_tasks = 5

    tasks = []
    for _ in range(num_tasks):
        organisation_name = f"test-org-{uuid.uuid4()}"
        tasks.append(
            Task.create(
                dummy_task.task_identifier,
                scheduled_for=timezone.now(),
                args=(organisation_name,),
            )
        )
    Task.objects.using(current_database).bulk_create(tasks)

    # When
    task_runs = run_tasks(current_database, 5)

    # Then
    assert len(task_runs) == num_tasks

    for task_run in task_runs:
        assert task_run.result == TaskResult.SUCCESS.value
        assert task_run.started_at
        assert task_run.finished_at
        assert task_run.error_details is None

    for task in tasks:
        task.refresh_from_db(using=current_database)
        assert task.completed


@pytest.mark.multi_database
@pytest.mark.task_processor_mode
def test_recurring_tasks__picked_up_but_not_executed__are_unlocked(
    current_database: str,
    settings: SettingsWrapper,
) -> None:
    # Given
    @register_recurring_task(run_every=timedelta(days=1))
    def my_task() -> None:
        pass

    initialise()

    recurring_task = RecurringTask.objects.using(current_database).get(
        task_identifier="test_unit_task_processor_processor.my_task"
    )

    # mimic the task having already been run so that it is next picked up,
    # but not executed
    now = timezone.now()
    one_minute_ago = now - timedelta(minutes=1)
    RecurringTaskRun.objects.using(current_database).create(
        task=recurring_task,
        started_at=one_minute_ago,
        finished_at=now,
        result=TaskResult.SUCCESS.name,
    )

    # When
    run_recurring_task(current_database)

    # Then
    recurring_task.refresh_from_db(using=current_database)
    assert recurring_task.is_locked is False


@pytest.mark.multi_database
@pytest.mark.task_processor_mode
def test_run_task__timeout__does_not_block(
    current_database: str,
    sleep_task: TaskHandler[[int]],
) -> None:
    """
    Verify that when a task times out, the calling thread (TaskRunner)
    does not block indefinitely waiting for the worker thread to finish.

    """
    # Given - a task that will take longer than the timeout
    task = Task.create(
        sleep_task.task_identifier,
        scheduled_for=timezone.now(),
        args=(10,),  # Task will sleep for 10 seconds
        timeout=timedelta(milliseconds=100),  # But timeout after 100ms
    )
    task.save(using=current_database)

    # When - we run the task
    start_time = time.time()
    task_runs = run_tasks(current_database)
    elapsed_time = time.time() - start_time

    # Then - the function should return quickly (within ~1 second)
    # Not block for 10 seconds waiting for the worker thread
    assert elapsed_time < 2.0, (
        f"run_tasks blocked for {elapsed_time:.2f} seconds, "
        "indicating it's waiting for the worker thread to finish"
    )

    # And the task should be marked as failed due to timeout
    assert len(task_runs) == 1
    task_run = task_runs[0]
    assert task_run.result == TaskResult.FAILURE.value
    assert task_run.error_details is not None
    assert "TimeoutError" in task_run.error_details

    task.refresh_from_db(using=current_database)
    assert task.completed is False
    assert task.is_locked is True


@pytest.mark.multi_database(transaction=True)
@pytest.mark.task_processor_mode
def test_run_tasks__timed_out_task_still_running__not_picked_again_until_finished(
    current_database: str,
    mocker: MockerFixture,
) -> None:
    # Given - a task that keeps running past its timeout until released
    mocker.patch(
        "task_processor.processor.LOCK_HEARTBEAT_INTERVAL",
        timedelta(milliseconds=50),
    )
    release = Event()
    calls: list[int] = []

    @register_task_handler(timeout=timedelta(milliseconds=100))
    def _blocking_task() -> None:
        calls.append(1)
        release.wait(10)

    task = Task.create(
        _blocking_task.task_identifier,
        scheduled_for=timezone.now(),
        timeout=timedelta(milliseconds=100),
    )
    task.save(using=current_database)

    # When - the first run times out while the callable is still running
    first_runs = run_tasks(current_database)
    task.refresh_from_db(using=current_database)
    claimed_at = task.locked_at
    time.sleep(0.3)
    second_runs = run_tasks(current_database)

    # Then - the task stays locked with a fresh lock and is not started again
    assert len(first_runs) == 1
    assert first_runs[0].result == TaskResult.FAILURE.value
    assert second_runs == []
    assert calls == [1]
    task.refresh_from_db(using=current_database)
    assert task.is_locked is True
    assert claimed_at is not None and task.locked_at is not None
    assert task.locked_at > claimed_at

    # When - the timed-out callable finally finishes
    release.set()
    for _ in range(50):
        task.refresh_from_db(using=current_database)
        if not task.is_locked:
            break
        time.sleep(0.1)

    # Then - the single failure is recorded and the task can be retried
    assert task.is_locked is False
    assert task.locked_at is None
    assert task.num_failures == 1
    assert TaskRun.objects.using(current_database).filter(task=task).count() == 1


PARENT_TRACE_ID = 0x0AF7651916CD43DD8448EB211C80319C
PARENT_SPAN_ID = 0xB7AD6B7169203331
TRACEPARENT = f"00-{PARENT_TRACE_ID:032x}-{PARENT_SPAN_ID:016x}-01"


@pytest.mark.parametrize(
    "trace_context, expected_parent_trace_id, expected_parent_span_id",
    [
        pytest.param(
            {"traceparent": TRACEPARENT},
            PARENT_TRACE_ID,
            PARENT_SPAN_ID,
            id="with_parent_span",
        ),
        pytest.param({}, None, None, id="empty_carrier"),
        pytest.param(None, None, None, id="null"),
    ],
)
def test_run_task__success__expected_span(
    trace_context: dict[str, str] | None,
    expected_parent_trace_id: int | None,
    expected_parent_span_id: int | None,
    run_tasks: RunTasksFixture,
    dummy_task: TaskHandler[[str, str]],
    span_exporter: InMemorySpanExporter,
) -> None:
    # Given
    task = Task.create(
        dummy_task.task_identifier,
        scheduled_for=timezone.now(),
        trace_context=trace_context,
    )
    task.save()

    # When
    run_tasks()

    # Then
    spans = span_exporter.get_finished_spans()
    task_spans = [s for s in spans if s.name == dummy_task.task_identifier]
    assert len(task_spans) == 1

    task_span = task_spans[0]
    assert task_span.attributes is not None
    assert task_span.attributes["task_identifier"] == dummy_task.task_identifier
    assert task_span.attributes["task_type"] == "standard"
    assert task_span.attributes["result"] == "success"
    assert getattr(task_span.parent, "trace_id", None) == expected_parent_trace_id
    assert getattr(task_span.parent, "span_id", None) == expected_parent_span_id


@pytest.mark.parametrize(
    "trace_context, expected_parent_trace_id, expected_parent_span_id",
    [
        pytest.param(
            {"traceparent": TRACEPARENT},
            PARENT_TRACE_ID,
            PARENT_SPAN_ID,
            id="with_parent_span",
        ),
        pytest.param({}, None, None, id="empty_carrier"),
        pytest.param(None, None, None, id="null"),
    ],
)
def test_run_task__failure__expected_span(
    trace_context: dict[str, str] | None,
    expected_parent_trace_id: int | None,
    expected_parent_span_id: int | None,
    run_tasks: RunTasksFixture,
    raise_exception_task: TaskHandler[[str]],
    span_exporter: InMemorySpanExporter,
) -> None:
    # Given
    task = Task.create(
        raise_exception_task.task_identifier,
        scheduled_for=timezone.now(),
        args=("test error",),
        trace_context=trace_context,
    )
    task.save()

    # When
    run_tasks()

    # Then
    spans = span_exporter.get_finished_spans()
    task_spans = [s for s in spans if s.name == raise_exception_task.task_identifier]
    assert len(task_spans) == 1

    task_span = task_spans[0]
    assert task_span.status.status_code == StatusCode.ERROR
    assert task_span.attributes is not None
    assert (
        task_span.attributes["task_identifier"] == raise_exception_task.task_identifier
    )
    assert task_span.attributes["task_type"] == "standard"
    assert task_span.attributes["result"] == "failure"
    assert getattr(task_span.parent, "trace_id", None) == expected_parent_trace_id
    assert getattr(task_span.parent, "span_id", None) == expected_parent_span_id


def test_delay_and_run__active_trace__propagates_to_task_span(
    run_tasks: RunTasksFixture,
    span_exporter: InMemorySpanExporter,
) -> None:
    # Given
    @register_task_handler()
    def _traced_task() -> None:
        pass

    tracer = trace.get_tracer("test")

    # When — enqueue within an active span
    with tracer.start_as_current_span("django-request") as request_span:
        task = _traced_task.delay()

    assert task is not None
    assert task.trace_context is not None
    assert "traceparent" in task.trace_context

    # Run the task
    run_tasks()

    # Then — verify full trace linkage
    spans = span_exporter.get_finished_spans()
    task_spans = [s for s in spans if s.name == _traced_task.task_identifier]
    assert len(task_spans) == 1

    task_span = task_spans[0]
    request_ctx = request_span.get_span_context()
    assert task_span.context.trace_id == request_ctx.trace_id
    assert task_span.parent is not None
    assert task_span.parent.span_id == request_ctx.span_id
