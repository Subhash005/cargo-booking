from app.logging_config import setup_logger
from app.booking import process_booking

# Configure logging once when the application starts
setup_logger()

email_text = """
Hello,

I want to book 500 kg of General Cargo from Hyderabad to Frankfurt.
Departure date: 2026-12-15.
No batteries included.

Thanks.
"""

result = process_booking(email_text)

print("\nBooking Result:")
print(result)