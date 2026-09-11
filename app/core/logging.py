"""Application logging configuration.

`setup_logging()` is called once during application startup, before any
log record is emitted. Application modules never configure handlers
themselves — they obtain a logger with `logging.getLogger(__name__)`
and let the root logger's handler do the work.
"""

import logging
from logging.config import dictConfig
from typing import Any

from app.core.config import settings

LOG_FORMAT = "%(asctime)s %(levelname)-8s %(name)s | %(message)s"
DATE_FORMAT = "%Y-%m-%d %H:%M:%S"

# Uvicorn installs its own handlers before this module runs. Re-pointing
# them at our handler keeps server output in the same format as ours.
UVICORN_LOGGERS = ("uvicorn", "uvicorn.error", "uvicorn.access")

# Third-party loggers that are too verbose at their default level.
# httpx emits one INFO record per outbound request, and the Anthropic
# SDK is built on it, so every agent turn would log twice.
THIRD_PARTY_LEVELS = {
    "httpx": "WARNING",
    "httpcore": "WARNING",
}


def build_logging_config() -> dict[str, Any]:
    """Return the dictConfig payload. Separated from application so it
    can be inspected or asserted on in tests."""
    loggers: dict[str, Any] = {
        name: {"handlers": ["console"], "level": "INFO", "propagate": False}
        for name in UVICORN_LOGGERS
    }
    loggers.update(
        {name: {"level": level} for name, level in THIRD_PARTY_LEVELS.items()}
    )

    return {
        "version": 1,
        # Leave loggers created before this call (uvicorn's) intact.
        "disable_existing_loggers": False,
        "formatters": {
            "standard": {
                "format": LOG_FORMAT,
                "datefmt": DATE_FORMAT,
            },
        },
        "handlers": {
            "console": {
                "class": "logging.StreamHandler",
                "formatter": "standard",
                "stream": "ext://sys.stdout",
            },
        },
        # Every application logger propagates to root, so one handler here
        # covers the whole package.
        "root": {
            "handlers": ["console"],
            "level": settings.log_level,
        },
        "loggers": loggers,
    }


def setup_logging() -> None:
    """Apply the logging configuration. Idempotent; safe to call once per process."""
    dictConfig(build_logging_config())
    logging.getLogger(__name__).info(
        "Logging configured (level=%s, env=%s)", settings.log_level, settings.app_env
    )
