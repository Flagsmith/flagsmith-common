import json
import logging
import logging.config
import os
import sys
import threading
from typing import Any

import structlog
import structlog.contextvars
import structlog.dev
import structlog.processors
import structlog.stdlib
from structlog.typing import EventDict, Processor, WrappedLogger
from typing_extensions import TypedDict

from common.core.constants import (
    LOGGING_DEFAULT_ROOT_LOG_LEVEL,
    LOGGING_EXC_INFO_EVENT_KEY,
)
from common.core.sentry import sentry_processor

logger = logging.getLogger(__name__)


class JsonRecord(TypedDict, extra_items=Any, total=False):  # type: ignore[call-arg]  # TODO https://github.com/python/mypy/issues/18176
    levelname: str
    message: str
    timestamp: str
    logger_name: str
    pid: int | None
    thread_name: str | None
    exc_info: str


def setup_logging(
    log_level: str = "INFO",
    log_format: str = "generic",
    logging_configuration_file: str | None = None,
    application_loggers: list[str] | None = None,
    extra_foreign_processors: list[Processor] | None = None,
    otel_processors: list[Processor] | None = None,
) -> None:
    """
    Set up logging for the application.

    This should be called early, before Django settings are loaded, to ensure
    that all log output is properly formatted from the start.

    Args:
        log_level: The log level for application code (e.g. "DEBUG", "INFO").
        log_format: Either "generic" or "json".
        logging_configuration_file: Path to a JSON logging config file.
            If provided, this takes precedence over other format options.
        application_loggers: Top-level logger names for application packages.
            These loggers are set to ``log_level`` while the root logger uses
            ``max(log_level, WARNING)`` to suppress noise from third-party
            libraries. If ``log_level`` is DEBUG, everything logs at DEBUG.
            structlog loggers always log at ``log_level``, so only stdlib
            loggers need to be listed.
        extra_foreign_processors: Additional structlog processors to run in
            the ``foreign_pre_chain`` for stdlib log records (e.g. the
            Gunicorn access log field extractor).
    """
    # A logging configuration file sets every level itself.
    structlog_log_level: int | None = None
    if logging_configuration_file:
        with open(logging_configuration_file) as f:
            config = json.load(f)
        logging.config.dictConfig(config)
    else:
        log_level_int = logging.getLevelNamesMapping()[log_level.upper()]
        structlog_log_level = log_level_int
        root_level_int = logging.getLevelNamesMapping()[LOGGING_DEFAULT_ROOT_LOG_LEVEL]
        # Suppress third-party noise at WARNING, but if the user requests
        # DEBUG, honour that for the entire process.
        effective_root_level = (
            log_level_int if log_level_int < logging.INFO else root_level_int
        )

        dict_config: dict[str, Any] = {
            "version": 1,
            "disable_existing_loggers": False,
            "handlers": {
                "console": {
                    "class": "logging.StreamHandler",
                    "stream": "ext://sys.stdout",
                    "level": log_level,
                },
            },
            "root": {
                "level": effective_root_level,
                "handlers": ["console"],
            },
            "loggers": {
                name: {"level": log_level, "handlers": [], "propagate": True}
                for name in application_loggers or []
            },
        }
        logging.config.dictConfig(dict_config)

    setup_structlog(
        log_format=log_format,
        extra_foreign_processors=extra_foreign_processors,
        otel_processors=otel_processors,
        log_level=structlog_log_level,
    )


def map_event_to_json_record(
    logger: WrappedLogger,
    method_name: str,
    event_dict: EventDict,
) -> EventDict:
    """Map structlog fields to match :class:`JsonRecord` output schema."""
    # Remove foreign record args injected by pass_foreign_args so they
    # don't leak into the rendered JSON output.
    event_dict.pop("positional_args", None)
    record: JsonRecord = {
        "message": event_dict.pop("event", ""),
        "levelname": event_dict.pop("level", "").upper(),
        "logger_name": event_dict.pop("logger", ""),
        "pid": os.getpid(),
        "thread_name": threading.current_thread().name,
    }
    if "exception" in event_dict:
        record["exc_info"] = event_dict.pop("exception")
    # Merge remaining structlog keys (e.g. extra_key from bind()) with the
    # canonical record so they appear in the JSON output.
    event_dict.update(record)
    return event_dict


class StructlogEventDict(dict[str, Any]):
    """A wrapper ensuring that Sentry's `LoggingIntegration`
    gets the bare event name instead of the whole dict repr.
    """

    def __str__(self) -> str:
        return str(self.get("event", ""))


def format_exc_info(
    logger: WrappedLogger,
    method_name: str,
    event_dict: EventDict,
) -> EventDict:
    """Run structlog's `format_exc_info`, keeping the original `exc_info`
    for later processing.
    """
    exc_info = event_dict.get("exc_info")
    event_dict = structlog.processors.format_exc_info(logger, method_name, event_dict)
    if exc_info:
        event_dict[LOGGING_EXC_INFO_EVENT_KEY] = exc_info
    return event_dict


def wrap_for_formatter(
    logger: WrappedLogger,
    method_name: str,
    event_dict: EventDict,
) -> tuple[tuple[EventDict], dict[str, Any]]:
    """Like `ProcessorFormatter.wrap_for_formatter`, but also passes
    `exc_info` to stdlib.

    Without `exc_info`, stdlib handlers like Sentry's
    `LoggingIntegration` treat the log as a plain message and lose the
    exception and its stack trace.
    """
    exc_info = event_dict.pop(LOGGING_EXC_INFO_EVENT_KEY, None)
    args, kwargs = structlog.stdlib.ProcessorFormatter.wrap_for_formatter(
        logger,
        method_name,
        StructlogEventDict(event_dict),
    )
    stdlib_kwargs: dict[str, Any] = {**kwargs}
    if exc_info:
        stdlib_kwargs["exc_info"] = exc_info
    return args, stdlib_kwargs


class ApplicationLoggerFactory(structlog.stdlib.LoggerFactory):
    """Create the stdlib logger behind each structlog logger at `log_level`."""

    def __init__(self, log_level: int | None) -> None:
        # Name `structlog.get_logger()` after its caller, not this module.
        super().__init__(ignore_frame_names=[__name__])
        self.log_level = log_level

    def __call__(self, *args: Any) -> logging.Logger:
        stdlib_logger = super().__call__(*args)
        if self.log_level is not None and not _has_level(stdlib_logger):
            stdlib_logger.setLevel(self.log_level)
        return stdlib_logger


def _has_level(stdlib_logger: logging.Logger) -> bool:
    """Whether `stdlib_logger` or an ancestor other than root has a level."""
    current: logging.Logger | None = stdlib_logger
    while current is not None and current is not logging.root:
        if current.level != logging.NOTSET:
            return True
        current = current.parent
    return False


def setup_structlog(
    log_format: str,
    extra_foreign_processors: list[Processor] | None = None,
    otel_processors: list[Processor] | None = None,
    log_level: int | None = None,
) -> None:
    """Configure structlog to route through stdlib logging.

    If `log_level` is given, structlog loggers log at that level.
    """

    if log_format == "json":
        renderer_processors: list[Processor] = [
            map_event_to_json_record,
            structlog.processors.JSONRenderer(),
        ]
    else:
        colors = sys.stdout.isatty() and structlog.dev._has_colors
        renderer_processors = [
            structlog.dev.ConsoleRenderer(colors=colors),
        ]

    foreign_pre_chain: list[Processor] = [
        structlog.contextvars.merge_contextvars,
        structlog.stdlib.add_logger_name,
        structlog.stdlib.add_log_level,
        structlog.processors.TimeStamper(fmt="iso"),
        structlog.processors.format_exc_info,
        structlog.stdlib.ExtraAdder(),
        *(extra_foreign_processors or []),
    ]

    formatter = structlog.stdlib.ProcessorFormatter(
        processors=[
            structlog.stdlib.ProcessorFormatter.remove_processors_meta,
            *renderer_processors,
        ],
        foreign_pre_chain=foreign_pre_chain,
        pass_foreign_args=True,
    )

    # Replace the formatter on existing root handlers with ProcessorFormatter.
    root = logging.getLogger()
    for handler in root.handlers:
        handler.setFormatter(formatter)

    structlog.configure(
        processors=[
            structlog.contextvars.merge_contextvars,
            structlog.stdlib.filter_by_level,
            structlog.stdlib.add_logger_name,
            structlog.stdlib.add_log_level,
            structlog.stdlib.PositionalArgumentsFormatter(),
            structlog.processors.StackInfoRenderer(),
            structlog.processors.UnicodeDecoder(),
            format_exc_info,
            structlog.processors.TimeStamper(fmt="iso"),
            sentry_processor,
            *(otel_processors or []),
            wrap_for_formatter,
        ],
        wrapper_class=structlog.stdlib.BoundLogger,
        context_class=dict,
        logger_factory=ApplicationLoggerFactory(log_level),
        cache_logger_on_first_use=True,
    )
