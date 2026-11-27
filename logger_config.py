
import logging
from pathlib import Path

# Store the log file in the project directory
LOG_FILE = Path(__file__).resolve().parent / "agent.log"

# Create the agent logger
logger = logging.getLogger("website_monitoring_agent")

logger.setLevel(logging.INFO)

# Prevent duplicate logging through parent loggers
logger.propagate = False

# Configure the file handler only once
if not logger.handlers:

    file_handler = logging.FileHandler(
        LOG_FILE,
        encoding="utf-8"
    )

    formatter = logging.Formatter(
        "%(asctime)s | %(levelname)s | %(message)s"
    )

    file_handler.setFormatter(formatter)

    logger.addHandler(file_handler)
