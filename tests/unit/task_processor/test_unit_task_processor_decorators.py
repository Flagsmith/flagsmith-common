import json
import logging
import typing
from datetime import timedelta
from unittest.mock import MagicMock

import pytest
from opentelemetry import baggage, context, trace
from pytest_django import DjangoCaptureOnCommitCallbacks
from pytest_django.fixtures import SettingsWrapper
from pytest_mock import MockerFixture

from common.test_tools import AssertMetricFixture
from task_processor.decorators import (
    register_recurring_task,
    register_task_handler,
)
from task_processor.exceptions import InvalidArgumentsError, TaskProcessingError
from task_processor.models import RecurringTask, Task, TaskPriority
from task_processor.task_registry import get_task, initialise
from task_processor.task_run_method import TaskRunMethod


@pytest.fixture
def mock_thread_class(
    mocker: MockerFixture,
) -> MagicMock:
    mock_thread_class = mocker.patch(
        "task_processor.decorators.Thread",
        return_value=mocker.MagicMock(),
    )
    return mock_thread_class


@pytest.mark.django_db
def test_register_task_handler_run_in_thread__transaction_commit_true__default(
    caplog: pytest.LogCaptureFixture,
    mock_thread_class: MagicMock,
    django_capture_on_commit_callbacks: DjangoCaptureOnCommitCallbacks,
) -> None:
    # Given
    caplog.set_level(logging.DEBUG)

    @register_task_handler()
    def my_function(*args: str, **kwargs: str) -> None:
        pass

    mock_thread = mock_thread_class.return_value

    args = ("foo",)
    kwargs = {"bar": "baz"}

    # When
    with django_capture_on_commit_callbacks(execute=True):
        my_function.run_in_thread(args=args, kwargs=kwargs)

    # Then
    mock_thread_class.assert_called_once()
    assert mock_thread_class.call_args.kwargs["target"] is not my_function.unwrapped
    assert mock_thread_class.call_args.kwargs["daemon"] is True
    mock_thread.start.assert_called_once()

    assert len(caplog.records) == 1
    assert (
        caplog.records[0].getMessage()
        == "Running function my_function in unmanaged thread."
    )


def test_register_task_handler_run_in_thread__transaction_commit__false(
    caplog: pytest.LogCaptureFixture,
    mock_thread_class: MagicMock,
) -> None:
    # Given
    caplog.set_level(logging.DEBUG)

    @register_task_handler(transaction_on_commit=False)
    def my_function(*args: typing.Any, **kwargs: typing.Any) -> None:
        pass

    mock_thread = mock_thread_class.return_value

    args = ("foo",)
    kwargs = {"bar": "baz"}

    # When
    my_function.run_in_thread(args=args, kwargs=kwargs)

    # Then
    mock_thread_class.assert_called_once()
    assert mock_thread_class.call_args.kwargs["target"] is not my_function.unwrapped
    assert mock_thread_class.call_args.kwargs["daemon"] is True
    mock_thread.start.assert_called_once()

    assert len(caplog.records) == 1
    assert (
        caplog.records[0].getMessage()
        == "Running function my_function in unmanaged thread."
    )


@pytest.mark.parametrize("raises", [False, True])
def test_register_task_handler_run_in_thread__callable_returns_or_raises__closes_database_connections(
    mocker: MockerFixture,
    mock_thread_class: MagicMock,
    raises: bool,
) -> None:
    # Given
    close_all = mocker.patch("task_processor.decorators.connections.close_all")
    calls: list[tuple[str, str]] = []

    @register_task_handler(
        task_name=f"test_run_in_thread_cleanup_{raises}",
        transaction_on_commit=False,
    )
    def my_function(arg: str, *, keyword_arg: str) -> None:
        calls.append((arg, keyword_arg))
        if raises:
            raise RuntimeError("task failed")

    # When
    my_function.run_in_thread(args=("positional",), kwargs={"keyword_arg": "keyword"})
    thread_target = mock_thread_class.call_args.kwargs["target"]

    if raises:
        with pytest.raises(RuntimeError, match="task failed"):
            thread_target()
    else:
        thread_target()

    # Then
    assert calls == [("positional", "keyword")]
    close_all.assert_called_once_with()


@pytest.mark.django_db
@pytest.mark.task_processor_mode
def test_register_recurring_task__task_processor_mode__creates_task(
    mocker: MockerFixture,
) -> None:
    # Given
    mock = mocker.Mock()
    mock.__name__ = "a_function"
    task_kwargs = {"first_arg": "foo", "second_arg": "bar"}
    run_every = timedelta(minutes=10)
    task_identifier = "mock.a_function"

    # When
    register_recurring_task(
        run_every=run_every,
        kwargs=task_kwargs,
    )(mock)

    # Then
    initialise()

    task = RecurringTask.objects.get(task_identifier=task_identifier)
    assert task.serialized_kwargs == json.dumps(task_kwargs)
    assert task.run_every == run_every

    assert get_task(task_identifier)
    assert task.callable is mock


@pytest.mark.django_db
def test_register_recurring_task__not_run_by_processor__does_nothing() -> None:
    # Given

    task_kwargs = {"first_arg": "foo", "second_arg": "bar"}
    run_every = timedelta(minutes=10)
    task_identifier = "test_unit_task_processor_decorators.some_function"

    # When
    @register_recurring_task(
        run_every=run_every,
        kwargs=task_kwargs,
    )
    def some_function(first_arg: str, second_arg: str) -> None:
        pass

    # Then
    assert not RecurringTask.objects.filter(task_identifier=task_identifier).exists()
    with pytest.raises(TaskProcessingError):
        assert get_task(task_identifier)


def test_register_task_handler__non_serializable_input__raises_invalid_arguments() -> (
    None
):
    # Given
    @register_task_handler()
    def my_function(*args: typing.Any, **kwargs: typing.Any) -> None:
        pass

    class NonSerializableObj:
        pass

    # When / Then
    with pytest.raises(InvalidArgumentsError):
        my_function(NonSerializableObj())


@pytest.mark.parametrize(
    "task_run_method", (TaskRunMethod.SEPARATE_THREAD, TaskRunMethod.SYNCHRONOUSLY)
)
def test_inputs_validation__run_without_task_processor__raises_invalid_arguments(
    settings: SettingsWrapper, task_run_method: TaskRunMethod
) -> None:
    # Given
    settings.TASK_RUN_METHOD = task_run_method

    @register_task_handler()
    def my_function(*args: typing.Any, **kwargs: typing.Any) -> None:
        pass

    class NonSerializableObj:
        pass

    # When / Then
    with pytest.raises(InvalidArgumentsError):
        my_function.delay(args=(NonSerializableObj(),))


@pytest.mark.django_db
def test_delay__task_queue_full__returns_none(settings: SettingsWrapper) -> None:
    # Given
    settings.TASK_RUN_METHOD = TaskRunMethod.TASK_PROCESSOR

    @register_task_handler(queue_size=1)
    def my_function(*args: typing.Any, **kwargs: typing.Any) -> None:
        pass

    for _ in range(10):
        Task.objects.create(
            task_identifier="test_unit_task_processor_decorators.my_function"
        )

    # When
    task = my_function.delay()

    # Then
    assert task is None


@pytest.mark.django_db
def test_delay__task_enqueued__expected_metrics(
    settings: SettingsWrapper,
    assert_metric: AssertMetricFixture,
) -> None:
    # Given
    settings.TASK_RUN_METHOD = TaskRunMethod.TASK_PROCESSOR

    @register_task_handler(queue_size=1)
    def my_function(*args: typing.Any, **kwargs: typing.Any) -> None:
        pass

    # When
    my_function.delay()

    # Then
    assert_metric(
        name="flagsmith_task_processor_enqueued_tasks_total",
        value=1.0,
        labels={"task_identifier": "test_unit_task_processor_decorators.my_function"},
    )


@pytest.mark.django_db
def test_create_task__with_priority__sets_expected_priority(
    settings: SettingsWrapper,
) -> None:
    # Given
    settings.TASK_RUN_METHOD = TaskRunMethod.TASK_PROCESSOR

    @register_task_handler(priority=TaskPriority.HIGH)
    def my_function(*args: typing.Any, **kwargs: typing.Any) -> None:
        pass

    for _ in range(10):
        Task.objects.create(
            task_identifier="test_unit_task_processor_decorators.my_function"
        )

    # When
    task = my_function.delay()

    # Then
    assert task
    assert task.priority == TaskPriority.HIGH


@pytest.mark.django_db(databases="__all__")
def test_delay__separate_task_database__saves_task_after_default_commit(
    settings: SettingsWrapper,
    django_capture_on_commit_callbacks: DjangoCaptureOnCommitCallbacks,
) -> None:
    # Given
    settings.TASK_RUN_METHOD = TaskRunMethod.TASK_PROCESSOR
    settings.TASK_PROCESSOR_DATABASES = ["task_processor"]
    settings.DATABASE_ROUTERS = ["task_processor.routers.TaskProcessorRouter"]

    @register_task_handler()
    def my_function(*args: typing.Any, **kwargs: typing.Any) -> None:
        pass

    # When
    with django_capture_on_commit_callbacks() as callbacks:
        task = my_function.delay()

        # Then
        assert task is not None
        assert not Task.objects.using("task_processor").exists()

    for callback in callbacks:
        callback()
    assert Task.objects.using("task_processor").filter(pk=task.pk).exists()


@pytest.mark.django_db(databases="__all__")
def test_delay__separate_task_database_with_queue_size__does_not_exceed_queue_size(
    settings: SettingsWrapper,
    django_capture_on_commit_callbacks: DjangoCaptureOnCommitCallbacks,
) -> None:
    # Given
    settings.TASK_RUN_METHOD = TaskRunMethod.TASK_PROCESSOR
    settings.TASK_PROCESSOR_DATABASES = ["task_processor"]
    settings.DATABASE_ROUTERS = ["task_processor.routers.TaskProcessorRouter"]

    @register_task_handler(queue_size=1)
    def my_function(*args: typing.Any, **kwargs: typing.Any) -> None:
        pass

    # When
    with django_capture_on_commit_callbacks(execute=True):
        for _ in range(4):
            my_function.delay()

    # Then
    assert (
        Task.objects.using("task_processor")
        .filter(task_identifier=my_function.task_identifier)
        .count()
        == 2
    )


@pytest.mark.django_db
def test_delay__active_trace__persists_trace_context_on_task() -> None:
    # Given
    @register_task_handler()
    def my_function() -> None: ...

    tracer = trace.get_tracer("test")

    # When
    with tracer.start_as_current_span("test-request"):
        task = my_function.delay()

    # Then
    assert task is not None
    assert task.trace_context is not None
    assert "traceparent" in task.trace_context


@pytest.mark.django_db
def test_delay__no_active_trace__persists_empty_trace_context() -> None:
    # Given
    @register_task_handler()
    def my_function() -> None: ...

    # When
    task = my_function.delay()

    # Then
    assert task is not None
    assert task.trace_context is None


@pytest.mark.django_db
def test_delay__baggage__persists_baggage_in_trace_context() -> None:
    # Given
    @register_task_handler()
    def my_function() -> None: ...

    tracer = trace.get_tracer("test")
    ctx = baggage.set_baggage("amplitude.device_id", "device-123")
    context.attach(ctx)

    # When
    with tracer.start_as_current_span("test-request"):
        task = my_function.delay()

    # Then
    assert task is not None
    assert task.trace_context is not None
    assert "baggage" in task.trace_context
    assert "amplitude.device_id=device-123" in task.trace_context["baggage"]
