import app.logging_config
from app.logging_config import BookingIDFilter, setup_logger
import logging

def test_without_bookingid():
  record = logging.LogRecord(
    name='test_logger',
    level=logging.INFO,
    pathname=__file__,
    lineno=10,
    msg='hello',
    args=(),
    exc_info=None
  )
  booking_filter = BookingIDFilter()
  booking_filter.filter(record)
  assert booking_filter.filter(record) is True
  assert record.booking_id == 'N/A'

def test_with_bookingid():
  record = logging.LogRecord(
    name='test_logger',
    level=logging.INFO,
    pathname=__file__,
    lineno=10,
    msg='hello',
    args=(),
    exc_info=None
  )
  record.booking_id = 'BK100'
  booking_filter = BookingIDFilter()
  booking_filter.filter(record)
  assert booking_filter.filter(record) is True
  assert record.booking_id == 'BK100'


def test_logger():
  setup_logger()
  logger = logging.getLogger()
  assert logger.name == 'root'
  assert logger.level == logging.INFO
  assert isinstance(logger.handlers[0], logging.StreamHandler)
  assert isinstance(logger.handlers[1], logging.handlers.RotatingFileHandler)