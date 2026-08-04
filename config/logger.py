import logging
from logging.handlers import TimedRotatingFileHandler
from pathlib import Path

logger = logging.getLogger(__name__)

class AppLogger:
    """Application-wide logger configuration and exception handler."""

    @staticmethod
    def setup() -> None:
        """Configure logging to file and console."""

        Path("logs").mkdir(parents=True, exist_ok=True)

        logging.basicConfig(
            level=logging.INFO,
            format="%(asctime)s [%(levelname)s] %(message)s",
            datefmt="%Y-%m-%d %H:%M:%S",
            handlers=[
                TimedRotatingFileHandler(
                    filename="logs/app.log",
                    when="midnight",
                    interval=1,
                    backupCount=7,
                    encoding="utf-8",
                    utc=False
                )
            ],
        )

    @staticmethod
    def log_uncaught_exceptions(exc_type, exc_value, exc_traceback) -> None:
        """Log uncaught exceptions with critical severity."""
        logger.critical("Uncaught exception occurred", exc_info=(exc_type, exc_value, exc_traceback))
