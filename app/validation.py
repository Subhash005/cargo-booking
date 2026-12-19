import datetime
import math


def validate_booking(booking_data):

  errors = []

  #WEIGHT VALIDATION
  weight_kg = booking_data["weight_kg"]

  MAX_WEIGHT = 50000

  if weight_kg is None:
    errors.append("Weight cannot be null.")
  elif type(weight_kg) not in (int, float):
    errors.append("Weight must be a positive number.")
  elif not math.isfinite(weight_kg):
    errors.append("Weight must be a finite number.")
  elif weight_kg <= 0:
    errors.append("Weight must be greater than 0.")
  elif weight_kg > MAX_WEIGHT:
    errors.append("Weight exceeded the maximum limit, max limit is 50,000 kg.")

  #DEPARTURE DATE VALIDATION
  departure_date = booking_data["departure_date"]

  if departure_date is None:
    errors.append("Departure date cannot be null.")
  elif not isinstance(departure_date, str): #if returns departure_date:20261212, a number
    errors.append("Departure date must be a string.")
  else:
    #convert string to datetime
    try:
      depature_date_obj = datetime.datetime.strptime(departure_date, "%Y-%m-%d")

      #check whether departure date is in future or not.
      current_date = datetime.date.today()

      if current_date >= depature_date_obj.date():
        errors.append("Departure date must be a future date.")
    except ValueError:
      errors.append("Invalid date format. Use YYYY-MM-DD.")

  #CARGO TYPE VALIDATION
  allowed_cargo_types = ["General Cargo","Electronics","Perishable Goods","Dangerous Goods"]

  cargo_type = booking_data["cargo_type"]

  if cargo_type is None:
      errors.append("Cargo type cannot be null.")

  elif not isinstance(cargo_type, str):
      errors.append("Cargo type must be a string.")

  elif not cargo_type.strip():
    errors.append("Cargo type cannot be null.")

  else:
    #transform the cargo type
    cargo_type = cargo_type.strip().title()

    if cargo_type not in allowed_cargo_types:
        errors.append("Unsupported cargo type.")
    else:
        booking_data["cargo_type"] = cargo_type

  #ORIGIN AND DESTINATION VALIDATION
  supported_airports = {'Hyderabad':'HYD','Frankfurt':'FRA','Delhi':'DEL','Mumbai':'BOM','London Heathrow':'LHR'}

  origin = booking_data["origin"]
  destination = booking_data["destination"]
  invalid_origin = False
  invalid_destination = False

  if origin is None:
    errors.append("Origin cannot be null.")
    invalid_origin = True

  elif not isinstance(origin, str):
      errors.append("Origin must be a string.")
      invalid_origin = True

  elif not origin.strip():
    errors.append("Origin cannot be null.")
    invalid_origin = True

  #modified to check for airport names and airport codes
  elif not any(origin.strip().title() in x or origin.strip().upper() in x for x in supported_airports.items()):
      errors.append("Unsupported origin airport.")
      invalid_origin = True

  #for destination
  if destination is None:
      errors.append("Destination cannot be null.")
      invalid_destination = True
  
  elif not isinstance(destination, str):
      errors.append("Destination must be a string.")
      invalid_destination = True
  
  elif not destination.strip():
    errors.append("Destination cannot be null.")
    invalid_destination = True

  #modified to check for airport names and airport codes
  elif not any(destination.strip().title() in x or destination.strip().upper() in x for x in supported_airports.items()):
      errors.append("Unsupported destination airport.")
      invalid_destination = True

  #helper function to convert to airport codes -> used in checking if both origin and destination are same
  def get_airport_code(airport):
    airport = airport.strip()
    if airport.title() in supported_airports.keys():
      return supported_airports[airport.title()]
    else:
      return airport.upper()
  if not invalid_destination and not invalid_origin:
    origin_tmp = get_airport_code(origin)
    destination_tmp = get_airport_code(destination)

  '''
  the above helper function converts the airport name to airport codes.
  when user enter name in any format , it will not cause any issue.
  '''
  if invalid_origin == False and invalid_destination == False and origin_tmp == destination_tmp:
    errors.append("Origin and destination cannot be the same.")

  #BATTERIES VALIDATION
  contains_battery = booking_data["contains_battery"]
  battery_details = booking_data['battery_details']

  if contains_battery is None:
    errors.append("Battery information cannot be null.")
  elif contains_battery:
    battery_details = booking_data["battery_details"]
    if battery_details is None:
      errors.append("Battery details cannot be null.")
    else:
      if not isinstance(battery_details, dict):
        errors.append("Battery details must be a dictionary.")
      else:
        battery_type = battery_details.get("battery_type")
        quantity = battery_details.get("quantity")

        if quantity is None or battery_type is None or not battery_type.strip():
          errors.append("Both battery_type and quantity must exist.")
        else:
          if type(quantity) is not int or  quantity <= 0:
            errors.append("Battery quantity must be positive integer greater than 0.")
          else:
            if not any(char.isalpha() for char in battery_type):
              errors.append("Battery type must be a string.")
            else:
              battery_type = battery_type.strip().title()
  elif contains_battery == False and battery_details is not None:
    errors.append("Battery details provided, but contains_battery is False.")
    
  return errors
