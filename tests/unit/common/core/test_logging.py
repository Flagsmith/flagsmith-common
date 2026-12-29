import json
import logging
import os
import sys
from pathlib import Path
from typing import TYPE_CHECKING, Callable, Generator
from unittest.mock import patch

import pytest
import sentry_sdk
import structlog
from sentry_sdk.envelope import Envelope
from sentry_sdk.transport import Transport
from structlog.typing import EventDict, WrappedLogger

from common.core.logging import setup_logging

if TYPE_CHECKING:
    from sentry_sdk._types import Event


@pytest.fixture(autouse=True)
def reset_logging() -> None:
    """Reset logging and structlog state before each test."""
    root = logging.getLogger()
    for handler in root.handlers[:]:
        root.removeHandler(handler)
    structlog.reset_defaults()


@pytest.fixture
def test_app_loggers() -> list[str]:
    return ["test"]


class MockSentryTransport(Transport):
    def __init__(self) -> None:
        self.events: list[Event] = []

    def capture_envelope(self, envelope: Envelope) -> None:
        if event := envelope.get_event():
            self.events.append(event)


@pytest.fixture
def sentry_transport_mock() -> Generator[MockSentryTransport, None, None]:
    transport = MockSentryTransport()
    sentry_sdk.init(transport=transport, transport_queue_size=0)
    yield transport
    sentry_sdk.flush()
    sentry_sdk.init(transport=None)


def test_setup_logging__generic_format__configures_stdlib(
    capsys: pytest.CaptureFixture[str],
    test_app_loggers: list[str],
) -> None:
    # Given
    setup_logging(
        log_level="DEBUG", log_format="generic", application_loggers=test_app_loggers
    )
    test_logger = logging.getLogger("test.generic")

    # When
    test_logger.info("hello world")

    # Then
    output = capsys.readouterr().out
    assert "hello world" in output


def test_setup_logging__json_format__stdlib_outputs_json(
    capsys: pytest.CaptureFixture[str],
    test_app_loggers: list[str],
) -> None:
    # Given
    setup_logging(
        log_level="DEBUG", log_format="json", application_loggers=test_app_loggers
    )
    test_logger = logging.getLogger("test.json_stdlib")

    # When
    test_logger.info("stdlib json message")

    # Then
    output = capsys.readouterr().out.strip()
    parsed = json.loads(output)
    assert parsed["message"] == "stdlib json message"
    assert parsed["levelname"] == "INFO"
    assert parsed["logger_name"] == "test.json_stdlib"
    assert "pid" in parsed
    assert "thread_name" in parsed


def test_setup_logging__json_format__structlog_outputs_json(
    capsys: pytest.CaptureFixture[str],
    test_app_loggers: list[str],
) -> None:
    # Given
    setup_logging(
        log_level="DEBUG", log_format="json", application_loggers=test_app_loggers
    )
    structured_logger = structlog.get_logger("test.json_structlog")

    # When
    structured_logger.info("structlog json message", extra_key="extra_value")

    # Then
    output = capsys.readouterr().out.strip()
    parsed = json.loads(output)
    assert parsed["message"] == "structlog json message"
    assert parsed["levelname"] == "INFO"
    assert parsed["logger_name"] == "test.json_structlog"
    assert parsed["pid"] == os.getpid()
    assert parsed["extra_key"] == "extra_value"


def test_setup_logging__generic_format__structlog_outputs_console(
    capsys: pytest.CaptureFixture[str],
    test_app_loggers: list[str],
) -> None:
    # Given
    setup_logging(
        log_level="DEBUG", log_format="generic", application_loggers=test_app_loggers
    )
    structured_logger = structlog.get_logger("test.generic_structlog")

    # When
    structured_logger.info("structlog console message")

    # Then
    output = capsys.readouterr().out
    assert "structlog console message" in output


def test_setup_logging__custom_config_file__loads_dictconfig(
    tmp_path: Path,
) -> None:
    # Given
    config = {
        "version": 1,
        "disable_existing_loggers": False,
        "handlers": {
            "console": {
                "class": "logging.StreamHandler",
                "stream": "ext://sys.stdout",
            },
        },
        "loggers": {
            "custom_config_test": {
                "level": "CRITICAL",
                "handlers": ["console"],
            },
        },
    }
    config_file = tmp_path / "logging.json"
    config_file.write_text(json.dumps(config))

    # When
    setup_logging(logging_configuration_file=str(config_file))

    # Then
    custom_logger = logging.getLogger("custom_config_test")
    assert custom_logger.level == logging.CRITICAL


def test_setup_logging__structlog_configured__sentry_processor_wired(
    capsys: pytest.CaptureFixture[str],
    test_app_loggers: list[str],
) -> None:
    # Given
    setup_logging(
        log_level="DEBUG",
        log_format="generic",
        application_loggers=test_app_loggers,
    )
    structured_logger = structlog.get_logger("test.sentry_proc")

    # When
    with patch("common.core.sentry.sentry_sdk") as mock_sentry:
        structured_logger.info("test sentry context", environment_id="env-1")

    # Then
    mock_sentry.set_context.assert_called_once()
    context = mock_sentry.set_context.call_args[0][1]
    assert context["environment_id"] == "env-1"


def test_setup_logging__json_format__structlog_exception_included(
    capsys: pytest.CaptureFixture[str],
    test_app_loggers: list[str],
) -> None:
    # Given
    setup_logging(
        log_level="DEBUG", log_format="json", application_loggers=test_app_loggers
    )
    structured_logger = structlog.get_logger("test.exc")

    # When
    try:
        raise ValueError("boom")
    except ValueError:
        structured_logger.exception("something failed")

    # Then
    output = capsys.readouterr().out.strip()
    parsed = json.loads(output)
    assert parsed["message"] == "something failed"
    assert parsed["levelname"] == "ERROR"
    assert "exc_info" in parsed
    assert "ValueError: boom" in parsed["exc_info"]


def test_setup_logging__json_format__stdlib_and_structlog_same_schema(
    capsys: pytest.CaptureFixture[str],
    test_app_loggers: list[str],
) -> None:
    # Given
    setup_logging(
        log_level="DEBUG", log_format="json", application_loggers=test_app_loggers
    )
    stdlib_logger = logging.getLogger("test.schema.stdlib")
    structured_logger = structlog.get_logger("test.schema.structlog")

    # When
    stdlib_logger.info("stdlib message")
    stdlib_output = capsys.readouterr().out.strip()

    structured_logger.info("structlog message")
    structlog_output = capsys.readouterr().out.strip()

    # Then
    expected_keys = {
        "timestamp",
        "message",
        "levelname",
        "logger_name",
        "pid",
        "thread_name",
    }
    stdlib_keys = set(json.loads(stdlib_output).keys())
    structlog_keys = set(json.loads(structlog_output).keys())
    assert stdlib_keys == structlog_keys == expected_keys


def test_setup_logging__info_level__root_at_warning() -> None:
    # Given / When
    setup_logging(log_level="INFO", log_format="generic")

    # Then
    root = logging.getLogger()
    assert root.level == logging.WARNING


def test_setup_logging__debug_level__root_at_debug() -> None:
    # Given / When
    setup_logging(log_level="DEBUG", log_format="generic")

    # Then
    root = logging.getLogger()
    assert root.level == logging.DEBUG


def test_setup_logging__application_loggers__set_to_log_level() -> None:
    # Given / When
    setup_logging(
        log_level="INFO",
        log_format="generic",
        application_loggers=["myapp", "mylib"],
    )

    # Then
    root = logging.getLogger()
    assert root.level == logging.WARNING
    assert logging.getLogger("myapp").level == logging.INFO
    assert logging.getLogger("mylib").level == logging.INFO


def test_setup_logging__application_loggers__third_party_filtered(
    capsys: pytest.CaptureFixture[str],
) -> None:
    # Given
    setup_logging(log_level="INFO", log_format="generic", application_loggers=["myapp"])
    app_logger = logging.getLogger("myapp.views")
    third_party_logger = logging.getLogger("urllib3.connectionpool")

    # When
    app_logger.info("app message")
    third_party_logger.info("noisy third-party message")

    # Then
    output = capsys.readouterr().out
    assert "app message" in output
    assert "noisy third-party message" not in output


def test_setup_logging__structlog_logger_not_in_application_loggers__logs_at_log_level(
    capsys: pytest.CaptureFixture[str],
) -> None:
    # Given
    otel_events: list[str] = []

    def record_otel_event(
        logger: WrappedLogger, method_name: str, event_dict: EventDict
    ) -> EventDict:
        otel_events.append(event_dict["event"])
        return event_dict

    setup_logging(
        log_level="INFO",
        log_format="generic",
        application_loggers=["myapp"],
        otel_processors=[record_otel_event],
    )
    structured_logger = structlog.get_logger("unlisted_domain")

    # When
    structured_logger.info("thing.happened")

    # Then
    assert "thing.happened" in capsys.readouterr().out
    assert otel_events == ["thing.happened"]
    assert logging.getLogger().level == logging.WARNING


def test_setup_logging__structlog_logger_with_level__keeps_level(
    capsys: pytest.CaptureFixture[str],
) -> None:
    # Given
    logging.getLogger("quiet_domain").setLevel(logging.ERROR)
    setup_logging(log_level="INFO", log_format="generic")
    structured_logger = structlog.get_logger("quiet_domain")
    child_structured_logger = structlog.get_logger("quiet_domain.child")

    # When
    structured_logger.info("quiet.info")
    structured_logger.error("quiet.error")
    child_structured_logger.info("quiet.child.info")

    # Then
    output = capsys.readouterr().out
    assert "quiet.info" not in output
    assert "quiet.error" in output
    assert "quiet.child.info" not in output


def test_setup_logging__custom_config_file__structlog_logger_level_unset(
    tmp_path: Path,
) -> None:
    # Given
    config_file = tmp_path / "logging.json"
    config_file.write_text(json.dumps({"version": 1}))
    setup_logging(logging_configuration_file=str(config_file))
    structured_logger = structlog.get_logger("configured_domain")

    # When
    structured_logger.info("configured.logged")

    # Then
    assert logging.getLogger("configured_domain").level == logging.NOTSET


def test_setup_logging__stdlib_error__sentry_captures_clean_message(
    capsys: pytest.CaptureFixture[str],
    test_app_loggers: list[str],
    sentry_transport_mock: "MockSentryTransport",
) -> None:
    """Verify Sentry receives the original message, not the rendered output."""
    # Given
    setup_logging(
        log_level="DEBUG", log_format="json", application_loggers=test_app_loggers
    )
    test_logger = logging.getLogger("test.sentry_compat")

    # When
    test_logger.error("order %s failed for %s", "ORD-123", "alice")

    # Then — the stream got JSON
    output = capsys.readouterr().out.strip()
    parsed = json.loads(output)
    assert parsed["message"] == "order ORD-123 failed for alice"

    # And — Sentry received the original message template, not the JSON blob.
    assert len(sentry_transport_mock.events) == 1
    assert (
        sentry_transport_mock.events[0].items()
        >= {
            "level": "error",
            "logger": "test.sentry_compat",
            "logentry": {
                "message": "order %s failed for %s",
                "formatted": "order ORD-123 failed for alice",
                "params": ["ORD-123", "alice"],
            },
        }.items()
    )


def test_setup_logging__structlog_exception__sentry_captures_with_context(
    capsys: pytest.CaptureFixture[str],
    test_app_loggers: list[str],
    sentry_transport_mock: "MockSentryTransport",
) -> None:
    """Verify structlog exceptions reach Sentry with context and traceback."""
    # Given
    setup_logging(
        log_level="DEBUG",
        log_format="json",
        application_loggers=test_app_loggers,
    )
    structured_logger = structlog.get_logger("test.sentry_structlog")
    expected_module_path = os.path.abspath(__file__)

    def _raise_and_log() -> None:
        try:
            raise RuntimeError("payment gateway timeout")
        except RuntimeError:
            structured_logger.exception("payment failed", order_id="ORD-456")

    expected_lineno = _raise_and_log.__code__.co_firstlineno + 2

    # When
    _raise_and_log()

    # Then — Sentry captured the event with exception and structlog context
    assert len(sentry_transport_mock.events) == 1
    event = sentry_transport_mock.events[0]
    assert (
        event.items()
        >= {
            "level": "error",
            "logger": "test.sentry_structlog",
            "logentry": {
                "message": "payment failed",
                "formatted": "payment failed",
                "params": [],
            },
            "platform": "python",
        }.items()
    )

    # And — exception traceback is correct
    exc = event["exception"]["values"][0]
    assert (
        exc.items()
        >= {
            "mechanism": {"type": "logging", "handled": True},
            "module": None,
            "type": "RuntimeError",
            "value": "payment gateway timeout",
        }.items()
    )
    frame = exc["stacktrace"]["frames"][-1]
    assert (
        frame.items()
        >= {
            "abs_path": expected_module_path,
            "function": "_raise_and_log",
            "module": "tests.unit.common.core.test_logging",
            "lineno": expected_lineno,
            "context_line": '            raise RuntimeError("payment gateway timeout")',
            "in_app": True,
        }.items()
    )

    # And — sentry_processor set the structlog context, without duplicating
    # the exception Sentry already has
    assert event["contexts"]["structlog"] == {
        "order_id": "ORD-456",
        "logger": "test.sentry_structlog",
    }


@pytest.mark.parametrize(
    "get_exc_info",
    [
        pytest.param(lambda exc: True, id="exc_info=True"),
        pytest.param(lambda exc: exc, id="exc_info=exc"),
        pytest.param(lambda exc: sys.exc_info(), id="exc_info=sys.exc_info()"),
    ],
)
def test_setup_logging__structlog_error_with_exc_info__sentry_captures_exception(
    capsys: pytest.CaptureFixture[str],
    test_app_loggers: list[str],
    sentry_transport_mock: "MockSentryTransport",
    get_exc_info: Callable[[BaseException], object],
) -> None:
    # Given
    setup_logging(
        log_level="DEBUG",
        log_format="json",
        application_loggers=test_app_loggers,
    )
    structured_logger = structlog.get_logger("test.sentry_exc_info")

    def _raise_and_log() -> None:
        try:
            raise ConnectionError("upstream unauthorised")
        except ConnectionError as exc:
            structured_logger.error(
                "api_call.failed", organisation__id=1, exc_info=get_exc_info(exc)
            )

    # When
    _raise_and_log()

    # Then — Sentry got an exception event titled with the event name
    assert len(sentry_transport_mock.events) == 1
    event = sentry_transport_mock.events[0]
    assert event["logentry"] == {
        "message": "api_call.failed",
        "formatted": "api_call.failed",
        "params": [],
    }
    exc = event["exception"]["values"][0]
    assert exc["type"] == "ConnectionError"
    assert exc["value"] == "upstream unauthorised"
    assert exc["stacktrace"]["frames"][-1]["function"] == "_raise_and_log"
    assert event["contexts"]["structlog"] == {
        "organisation__id": 1,
        "logger": "test.sentry_exc_info",
    }

    # And — the JSON output still has the rendered traceback
    parsed = json.loads(capsys.readouterr().out.strip())
    assert parsed["message"] == "api_call.failed"
    assert parsed["organisation__id"] == 1
    assert parsed["exc_info"].startswith("Traceback (most recent call last):\n")
    assert parsed["exc_info"].endswith("ConnectionError: upstream unauthorised")
    assert "_exc_info" not in parsed


def test_setup_logging__structlog_error_without_exception__sentry_message_is_event(
    capsys: pytest.CaptureFixture[str],
    test_app_loggers: list[str],
    sentry_transport_mock: "MockSentryTransport",
) -> None:
    # Given
    setup_logging(
        log_level="DEBUG",
        log_format="json",
        application_loggers=test_app_loggers,
    )
    structured_logger = structlog.get_logger("test.sentry_message")

    # When
    structured_logger.error("webhook.failed", organisation__id=1, status_code=500)

    # Then
    assert len(sentry_transport_mock.events) == 1
    event = sentry_transport_mock.events[0]
    assert event["logentry"] == {
        "message": "webhook.failed",
        "formatted": "webhook.failed",
        "params": [],
    }
    assert "exception" not in event
    assert event["contexts"]["structlog"] == {
        "organisation__id": 1,
        "status_code": 500,
        "logger": "test.sentry_message",
    }


@pytest.mark.freeze_time("2023-12-08T06:05:47+00:00")
def test_setup_logging__stdlib_exception__sentry_captures_exc_info(
    capsys: pytest.CaptureFixture[str],
    test_app_loggers: list[str],
    sentry_transport_mock: "MockSentryTransport",
) -> None:
    """Verify Sentry receives full exception info from stdlib loggers."""
    # Given
    setup_logging(
        log_level="DEBUG",
        log_format="json",
        application_loggers=test_app_loggers,
    )
    test_logger = logging.getLogger("test.sentry_exc")
    expected_module_path = os.path.abspath(__file__)

    def _raise_and_log() -> None:
        try:
            raise ValueError("something broke")
        except ValueError:
            test_logger.error("request failed", exc_info=True)

    expected_lineno = _raise_and_log.__code__.co_firstlineno + 2
    expected_tb_string = (
        "Traceback (most recent call last):\n"
        f'  File "{expected_module_path}",'
        f" line {expected_lineno}, in _raise_and_log\n"
        '    raise ValueError("something broke")\n'
        "ValueError: something broke"
    )

    # When
    _raise_and_log()

    # Then — Sentry captured the exception with full traceback
    assert len(sentry_transport_mock.events) == 1
    event = sentry_transport_mock.events[0]
    assert (
        event.items()
        >= {
            "level": "error",
            "logger": "test.sentry_exc",
            "logentry": {
                "message": "request failed",
                "formatted": "request failed",
                "params": [],
            },
            "platform": "python",
        }.items()
    )

    # And — exception traceback is correct
    exc = event["exception"]["values"][0]
    assert (
        exc.items()
        >= {
            "mechanism": {"type": "logging", "handled": True},
            "module": None,
            "type": "ValueError",
            "value": "something broke",
        }.items()
    )
    frame = exc["stacktrace"]["frames"][-1]
    assert (
        frame.items()
        >= {
            "abs_path": expected_module_path,
            "function": "_raise_and_log",
            "module": "tests.unit.common.core.test_logging",
            "lineno": expected_lineno,
            "context_line": '            raise ValueError("something broke")',
            "in_app": True,
        }.items()
    )

    # And — the JSON output has a formatted traceback string, not a list
    output = capsys.readouterr().out.strip()
    parsed = json.loads(output)
    assert parsed == {
        "timestamp": "2023-12-08T06:05:47Z",
        "message": "request failed",
        "levelname": "ERROR",
        "logger_name": "test.sentry_exc",
        "pid": os.getpid(),
        "thread_name": "MainThread",
        "exc_info": expected_tb_string,
    }


def test_setup_logging__default_args__root_at_warning() -> None:
    # Given / When
    setup_logging()

    # Then
    root = logging.getLogger()
    assert root.level == logging.WARNING
