import os
import logging
from logging.handlers import RotatingFileHandler

_logging_initialized = False
LOG_DIR = "logs"


def setup_logging():
    """Initializes standard Python logging with RotatingFileHandler writing to logs/app.log."""
    global _logging_initialized
    if _logging_initialized:
        return

    os.makedirs(LOG_DIR, exist_ok=True)
    log_file = os.path.join(LOG_DIR, "app.log")

    formatter = logging.Formatter(
        "%(asctime)s | %(levelname)s | %(name)s | %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S"
    )

    root_logger = logging.getLogger()
    root_logger.setLevel(logging.INFO)

    # 1. Rotating File Handler (10MB max per log file, 3 backups)
    if not any(isinstance(h, RotatingFileHandler) for h in root_logger.handlers):
        file_handler = RotatingFileHandler(log_file, maxBytes=10 * 1024 * 1024, backupCount=3, encoding="utf-8")
        file_handler.setFormatter(formatter)
        root_logger.addHandler(file_handler)

    # 2. Console Handler
    if not any(isinstance(h, logging.StreamHandler) and not isinstance(h, RotatingFileHandler) for h in root_logger.handlers):
        console_handler = logging.StreamHandler()
        console_handler.setFormatter(formatter)
        root_logger.addHandler(console_handler)

    _logging_initialized = True


def get_run_logger(run_id: str, workflow_type: str = "generation") -> logging.Logger:
    """Creates a per-run logger writing to logs/run_<run_id>.log.

    Each generation/editing run gets its own log file for easy debugging.
    The logger name is unique per run_id so handlers aren't duplicated.

    Format: timestamp | LEVEL | run=<short_id> | node | message

    Usage in workflow nodes:
        run_log = get_run_logger(state.run_id, "generation")
        run_log.info("research | START")
        run_log.info("research | COMPLETE results=6")
    """
    os.makedirs(LOG_DIR, exist_ok=True)

    short_id = run_id[:8] if len(run_id) > 8 else run_id
    logger_name = f"run.{run_id}"
    run_logger = logging.getLogger(logger_name)

    # Avoid adding duplicate handlers if called multiple times with the same run_id
    if run_logger.handlers:
        return run_logger

    run_logger.setLevel(logging.DEBUG)
    run_logger.propagate = False  # Don't duplicate to root/app.log

    log_file = os.path.join(LOG_DIR, f"run_{short_id}.log")
    formatter = logging.Formatter(
        f"%(asctime)s | %(levelname)s | run={short_id} | %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S"
    )

    file_handler = logging.FileHandler(log_file, encoding="utf-8")
    file_handler.setFormatter(formatter)
    run_logger.addHandler(file_handler)

    # Log the run start header
    run_logger.info(f"{workflow_type} | START")

    return run_logger
