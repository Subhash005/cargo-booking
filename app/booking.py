import uuid
import logging
from app.extraction import extract_booking
from app.validation import validate_booking
from app.email_utils import generate_clarification_message


def process_booking(email_text):
  booking_id = str(uuid.uuid4())
  booking_logger = logging.LoggerAdapter(
    logging.getLogger(),
    {"booking_id": booking_id}
  )


  booking_logger.info('Booking process started.')
  response = extract_booking(email_text, booking_logger)
  booking_data = response['booking_data']
  error = response['error']

  if error is not None:
    booking_logger.error('Booking extraction failed: %s.', error)
    #return error
    return {
      "status": "extraction_failed",
      "booking_data": None,
      "error": error
    }
  
  errors = validate_booking(booking_data)

  if not errors:
    booking_logger.info('Booking is ready for human review.')
    return {
      "status": "success",
      "booking_data": booking_data,
      "errors": [],
      "booking_id": booking_id,
      "message": "Booking is ready for human review."
    }
  
  else:
    booking_logger.warning("Booking validation failed: %s", errors)
    clarification_email = generate_clarification_message(errors)
    #return clarification_email
    return {
      "status": "validation_failed",
      "booking_data": booking_data,
      "errors": errors,
      'booking_id':booking_id,
      "clarification_email": clarification_email
    }
