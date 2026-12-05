
import logging
from logging.handlers import RotatingFileHandler
from pathlib import Path

class BookingIDFilter(logging.Filter):
    def filter(self, record):
        if not hasattr(record, "booking_id"):
            record.booking_id = "N/A"
        return True


def setup_logger():

    log_dir = Path(__file__).resolve().parent.parent / "logs"
    log_dir.mkdir(exist_ok=True)

    root_logger = logging.getLogger()
    root_logger.setLevel(logging.INFO)

    # Prevent duplicate handlers
    for handler in root_logger.handlers[:]:
        root_logger.removeHandler(handler)
        handler.close()

    # Create handlers
    stream_handler = logging.StreamHandler()

    rotating_file_handler = RotatingFileHandler(
        filename=log_dir / "booking_app.log",
        mode="a",
        maxBytes=1024,
        backupCount=3,
        encoding="utf-8"
    )

    # Formatter
    formatter = logging.Formatter(
        "%(asctime)s - %(levelname)s - %(booking_id)s - %(message)s"
    )

    stream_handler.setFormatter(formatter)
    rotating_file_handler.setFormatter(formatter)

    # Custom filter
    booking_id_filter = BookingIDFilter()
    stream_handler.addFilter(booking_id_filter)
    rotating_file_handler.addFilter(booking_id_filter)

    # Attach handlers
    root_logger.addHandler(stream_handler)
    root_logger.addHandler(rotating_file_handler)

    return root_logger
