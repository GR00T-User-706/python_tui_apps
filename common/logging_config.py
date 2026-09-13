from __future__ import annotations

import logging
import logging.handlers
from pathlib import Path


DEFAULT_LOG_DIR_NAME = "logs"
DEFAULT_LOG_FILE_NAME = "application.log"

_configured_loggers: set[Path] = set()


def configure_logging(
    app_name: str,
    log_directory: str | Path | None = None,
    level: int = logging.INFO,
    max_bytes: int = 5 * 1024 * 1024,
    backup_count: int = 3,
) -> Path:
    """
    Configure reusable application logging.

    Each application can call this once during startup. Logs default to:

        <application directory>/logs/<app_name>.log

    A rotating file handler prevents an unattended application from growing
    its log without bound.
    """
    if log_directory is None:
        log_directory = Path.cwd() / DEFAULT_LOG_DIR_NAME
    else:
        log_directory = Path(log_directory).expanduser()

    log_directory.mkdir(parents=True, exist_ok=True)

    log_file = log_directory / f"{app_name}.log"
    resolved_log_file = log_file.resolve()

    if resolved_log_file in _configured_loggers:
        return resolved_log_file

    root_logger = logging.getLogger()
    root_logger.setLevel(level)

    formatter = logging.Formatter(
        "%(asctime)s [%(levelname)s] %(name)s: %(message)s"
    )

    handler = logging.handlers.RotatingFileHandler(
        resolved_log_file,
        maxBytes=max_bytes,
        backupCount=backup_count,
        encoding="utf-8",
    )
    handler.setLevel(level)
    handler.setFormatter(formatter)

    root_logger.addHandler(handler)
    _configured_loggers.add(resolved_log_file)

    return resolved_log_file


def get_logger(name: str) -> logging.Logger:
    """Return a standard Python logger for an application module."""
    return logging.getLogger(name)
