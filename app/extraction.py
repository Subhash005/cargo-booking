from app.config import client, MODEL_NAME
import json
from groq import AuthenticationError, RateLimitError, APIConnectionError, APITimeoutError, APIStatusError

#DEFINE THE SCHEMA
cargo_schema = {
    "type": "object",
    "properties": {
        "origin": {"type": ["string", "null"]},
        "destination": {"type": ["string", "null"]},
        "cargo_type": {"type": ["string", "null"]},
        "weight_kg": {"type": ["number", "null"]},
        "departure_date": {"type": ["string", "null"]},
        "contains_battery": {"type": ["boolean", "null"]},
        "battery_details": {
            "type": ["object", "null"],
            "properties": {
                "battery_type": {"type": ["string", "null"]},
                "quantity": {"type": ["integer", "null"]}
            },
            "required": ["battery_type", "quantity"],
            "additionalProperties": False
                            }
    },
    "required": [
        "origin",
        "destination",
        "cargo_type",
        "weight_kg",
        "departure_date",
        "contains_battery",
        "battery_details"
    ],
    "additionalProperties": False
}

#DEFINE SYSTEM PROMPT
system_prompt = """
            You are a cargo booking information extraction assistant.

            Extract the requested information from the customer email.
            If information is not provided, return null.
            Do not invent or assume missing information.

            IMPORTANT:
            Return all departure dates in YYYY-MM-DD format.
            For example, 15 November 2026 must be returned as 2026-11-15.

            For cargo_type, select exactly one value from:
            - General cargo
            - Electronics
            - Perishable goods
            - Dangerous goods

            Map customer descriptions to the closest applicable category.
            Only classify cargo when the customer's description provides sufficient information.
            If the cargo description is ambiguous or cannot confidently be assigned to an approved category, return null.
            Never invent or assume cargo details.

            For battery information:

              - If the customer confirms batteries are present,
                set contains_battery to true and extract the details.
              - If the customer confirms no batteries are present,
                set contains_battery to false and battery_details to null.
              - If battery presence is not specified,
                set contains_battery to null and battery_details to null.
              - Never assume that electronic equipment contains batteries.
              - Never invent battery information.
              - If the customer provides contradictory statements about
                battery presence, set contains_battery to null
                and battery_details to null. Never choose one statement
                over another.
             """

def extract_booking(email_text, booking_logger):
  try:
    response = client.chat.completions.create(
      model=MODEL_NAME,

      messages=[
          {
              "role": "system",
              "content": system_prompt
          },
          {
              "role": "user",
              "content": email_text
          }
      ],

      #tell the api to enforce this output format
      response_format={
          "type": "json_schema",
          "json_schema": {
              "name": "cargo_booking",
              "strict": True,
              "schema": cargo_schema
          }
      }

    )
    booking_data = json.loads(response.choices[0].message.content)
    booking_logger.info('Booking extraction successful.')
    return {'booking_data':booking_data,'error':None}

  except AuthenticationError as e: #error code 401, invalid auth code
    booking_logger.error("Authentication failed: %s", e)
    return {'booking_data':None, 'error':'Authentication failed.'}

  except RateLimitError as e: #error code 429, too many request
    booking_logger.error("Rate limit exceeded: %s", e)
    return {'booking_data':None, 'error':'Rate limit exceeded.'}
    
  #APITimeoutError is a child of APIConnectionError class
  #When we get Timeout error, parent APIConnectionError catches it if placed first, so order is important
  except APITimeoutError as e: #error code 504, timeout -> request takes too long
    booking_logger.error("API request timed out: %s", e)
    return {'booking_data':None, 'error':'Request timed out.'}
    
  except APIConnectionError as e: #error code 500, server error
    booking_logger.error("API connection error: %s", e)
    return {'booking_data':None, 'error':'Connection failed.'}

  except APIStatusError as e: #catch other unsuccessful HTTP response, not handled above
    booking_logger.error("API request failed: %s", e)
    return {'booking_data':None, 'error':'API request failed.'}

  except Exception as e:
    booking_logger.exception("Unexpected error during booking extraction")  #to capture traceback
    return {'booking_data':None, 'error':'Unexpected application error.'}

