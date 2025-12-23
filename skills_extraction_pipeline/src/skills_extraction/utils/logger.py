"""
Structured Logging
==================

Configures structured logging using structlog for the pipeline.
"""

import logging
import sys
from pathlib import Path
from typing import Any, Literal

import structlog


def setup_logging(
    level: str = "INFO",
    format: Literal["console", "json"] = "console",
    log_file: str | Path | None = None,
) -> None:
    """Configure structured logging for the application."""
    numeric_level = getattr(logging, level.upper(), logging.INFO)

    # Configure standard logging first
    logging.basicConfig(
        format="%(message)s",
        stream=sys.stdout,
        level=numeric_level,
        force=True,
    )

    # Configure structlog
    if format == "json":
        renderer = structlog.processors.JSONRenderer()
    else:
        renderer = structlog.dev.ConsoleRenderer(colors=True)

    structlog.configure(
        processors=[
            structlog.stdlib.add_log_level,
            structlog.processors.TimeStamper(fmt="ISO"),
            structlog.processors.StackInfoRenderer(),
            structlog.processors.UnicodeDecoder(),
            renderer,
        ],
        wrapper_class=structlog.make_filtering_bound_logger(numeric_level),
        context_class=dict,
        logger_factory=structlog.PrintLoggerFactory(),
        cache_logger_on_first_use=True,
    )

    # Add file handler if specified
    if log_file:
        log_path = Path(log_file)
        log_path.parent.mkdir(parents=True, exist_ok=True)
        file_handler = logging.FileHandler(log_path, encoding="utf-8")
        file_handler.setLevel(numeric_level)
        logging.getLogger().addHandler(file_handler)


def get_logger(name: str | None = None) -> structlog.BoundLogger:
    """Get a logger instance."""
    return structlog.get_logger(name or "skills_extraction")


class PipelineLogger:
    """Context manager for pipeline step logging with timing."""

    def __init__(
        self,
        operation: str,
        logger: structlog.BoundLogger | None = None,
    ) -> None:
        self.operation = operation
        self.logger = logger or get_logger("pipeline")
        self.start_time: float | None = None

    def __enter__(self) -> structlog.BoundLogger:
        import time
        self.start_time = time.time()
        self.logger.info(f"Starting: {self.operation}")
        return self.logger

    def __exit__(
        self,
        exc_type: type[BaseException] | None,
        exc_val: BaseException | None,
        exc_tb: Any,
    ) -> bool:
        import time
        if self.start_time is None:
            return False

        elapsed = time.time() - self.start_time

        if exc_type is None:
            self.logger.info(
                f"Completed: {self.operation}",
                elapsed_seconds=round(elapsed, 2),
            )
        else:
            self.logger.error(
                f"Failed: {self.operation}",
                elapsed_seconds=round(elapsed, 2),
                error=str(exc_val),
            )

        return False


def log_config(config: Any, logger: structlog.BoundLogger | None = None) -> None:
    """Log configuration settings."""
    log = logger or get_logger("config")
    log.info(
        "Configuration loaded",
        input_file=str(getattr(config.input, "file_path", "N/A")),
        text_column=getattr(config.input, "text_column", "N/A"),
        output_file=str(getattr(config.output, "file_path", "N/A")),
    )


def log_dataframe_info(
    df: Any,
    name: str = "DataFrame",
    logger: structlog.BoundLogger | None = None,
) -> None:
    """Log basic information about a DataFrame."""
    log = logger or get_logger("data")
    log.info(
        f"{name} info",
        rows=len(df),
        columns=len(df.columns),
    )