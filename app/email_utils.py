import textwrap

def generate_clarification_message(errors):
  error_messages = ''
  for i, message in enumerate(errors, start=1):
    error_messages += f"{i}. {message}\n"
    
  customer_email = f'''
  Hello,

  Thank you for your cargo booking request.

  Before we can proceed, could you please clarify the following information?

  {error_messages}
  Once we receive these details, we can proceed with your booking.

  Regards,
  
  Cargo Booking Team
  '''
  customer_email = textwrap.dedent(customer_email)
  return customer_email
