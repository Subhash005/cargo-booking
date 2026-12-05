import datetime

def validate_booking(booking_data):

  errors = []

  #WEIGHT VALIDATION
  weight_kg = booking_data["weight_kg"]

  if weight_kg is None:
    errors.append("Weight cannot be null.")
  elif weight_kg <= 0:
    errors.append("Weight must be greater than 0.")

  #DEPARTURE DATE VALIDATION
  departure_date = booking_data["departure_date"]

  if departure_date is None:
    errors.append("Departure date cannot be null.")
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

  if cargo_type is None or not cargo_type.strip():
    errors.append("Cargo type cannot be null.")

  else:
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

  if origin is None or not origin.strip():
    errors.append("Origin cannot be null.")
    invalid_origin = True
  elif origin.strip().title() not in supported_airports:
      errors.append("Unsupported origin airport.")
      invalid_origin = True

  if destination is None or not destination.strip():
    errors.append("Destination cannot be null.")
    invalid_destination = True
  elif destination.strip().title() not in supported_airports:
      errors.append("Unsupported destination airport.")
      invalid_destination = True
  if invalid_origin == False and invalid_destination == False and origin.strip().title() == destination.strip().title():
    errors.append("Origin and destination cannot be the same.")

  #BATTERIES VALIDATION
  contains_battery = booking_data["contains_battery"]

  if contains_battery is None:
    errors.append("Battery information cannot be null.")
  elif contains_battery:
    battery_details = booking_data["battery_details"]
    if battery_details is None:
      errors.append("Battery details cannot be null.")
    else:
      battery_type = battery_details["battery_type"]
      quantity = battery_details["quantity"]
      if quantity is None or battery_type is None or not battery_type.strip():
        errors.append("Both battery_type and quantity must exist.")
      else:
        if type(quantity) is not int or  quantity <= 0:
          errors.append("Battery quantity must be positive integer greater than 0.")
        else:
          battery_type = battery_type.strip().title()
  return errors
