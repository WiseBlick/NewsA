import logging
from pathlib import Path

class AppLogger:
    """Application-wide logger configuration and exception handler."""

    @staticmethod
    def setup() -> None:
        """Configure logging to file and console."""
        Path("logs").mkdir(exist_ok=True)
        logging.basicConfig(
            level=logging.INFO,
            format="%(asctime)s [%(levelname)s] %(message)s",
            datefmt="%Y-%m-%d %H:%M:%S",
            handlers=[
                logging.FileHandler("logs/app.log", encoding="utf-8"),
                # logging.StreamHandler()
            ]
        )

    @staticmethod
    def log_uncaught_exceptions(exc_type, exc_value, exc_traceback) -> None:
        """Log uncaught exceptions with critical severity."""
        logging.critical("Uncaught exception occurred", exc_info=(exc_type, exc_value, exc_traceback))
