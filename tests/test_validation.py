from app.validation import validate_booking
import pytest
import datetime

booking_data = {
    "origin": "Mumbai",
    "destination": "London Heathrow",
    "cargo_type": "Electronics",
    "weight_kg": None,
    "departure_date": "2026-12-15",
    "contains_battery": False,
    "battery_details": None
}
@pytest.mark.parametrize("weight,expected_error",[(100,False),(500,False),(0,True),(-10,True),(None,True)])
def test_weight_validation(weight, expected_error):
  booking_data['weight_kg'] = weight
  errors = validate_booking(booking_data)
  errors = [error for error in errors if 'weight' in error.lower()] #FILTERING ONLY THE WEIGHT ERRORS, THIS LIST WON'T HAVE OTHER ERRORS
  assert (len(errors) != 0) == expected_error

@pytest.mark.parametrize("depature_date,expected_error",[('2027-02-15',False),
((datetime.date.today()-datetime.timedelta(days=1)).strftime('%Y-%m-%d'),True),
(datetime.date.today().strftime('%Y-%m-%d'),True),
('15-01-2027',True),
(None,True)])
def test_departure_date_validation(depature_date, expected_error):
  booking_data['departure_date'] = depature_date
  errors = validate_booking(booking_data)
  errors = [error for error in errors if 'date' in error.lower()]
  assert (len(errors) != 0) == expected_error

@pytest.mark.parametrize("cargo_type,expected_error",[('Electronics','valid'),
('General Cargo','valid'),
('Perishable Goods','valid'),
('Dangerous Goods','valid'),
('Furniture','invalid'),
(None,'invalid')])
def test_cargo_type_validation(cargo_type, expected_error):
  booking_data['cargo_type'] = cargo_type
  errors = validate_booking(booking_data)
  errors = [error for error in errors if 'cargo' in error.lower()]
  if not errors:
    status = 'valid'
  else:
    status = 'invalid'
  assert status == expected_error

@pytest.mark.parametrize("origin,expected_error",[('Mumbai','valid'),
('Delhi','valid'),
('Hyderabad','valid'),
('Frankfurt','valid'),
('London Heathrow','valid'),
('Paris','invalid'),
('', 'invalid'),
(None,'invalid')])
def test_origin_validation(origin, expected_error):
  booking_data['destination'] = 'Italy' #our sample booking data has destination as 'London Heathrow', it origin is also 'London Heathrow' we get invalid error.
  booking_data['origin'] = origin
  errors = validate_booking(booking_data)
  errors = [error for error in errors if 'origin' in error.lower()]

  if not errors:
    status = 'valid'
  else:
    status = 'invalid'
  assert status == expected_error

@pytest.mark.parametrize("destination,expected_error",[('Mumbai','valid'),
('Delhi','valid'),
('Hyderabad','valid'),
('Frankfurt','valid'),
('London Heathrow','valid'),
('Paris','invalid'),
('', 'invalid'),
(None,'invalid')])
def test_destination_validation(destination, expected_error):
  booking_data['destination'] = destination
  booking_data['origin'] = 'Italy'
  errors = validate_booking(booking_data)
  errors = [error for error in errors if 'destination' in error.lower()]

  if not errors:
    status = 'valid'
  else:
    status = 'invalid'
  assert status == expected_error

@pytest.mark.parametrize("contains_battery,battery_details,expected_error",[(True,{'battery_type': 'lithium-ion', 'quantity': 5},'valid'),
(False,None,'valid'),
(None,None,'invalid')])
def test_battery_validation(contains_battery, battery_details, expected_error):
  booking_data['contains_battery'] = contains_battery
  booking_data['battery_details'] = battery_details
  errors = validate_booking(booking_data)
  errors = [error for error in errors if 'battery' in error.lower()]
  if not errors:
    status = 'valid'
  else:
    status = 'invalid'
  assert status == expected_error

@pytest.mark.parametrize("contains_battery,battery_details,expected_error",[(True,None,'invalid'),
(True,{'battery_type': None, 'quantity': 5},'invalid'),
(True,{'battery_type': '', 'quantity': 5},'invalid'),
(True,{'battery_type': 'Lithium-ion', 'quantity': None},'invalid'),
(True,{'battery_type': 'Lithium-ion', 'quantity': 5},'valid'),
(True,{'battery_type': 'Lithium-ion', 'quantity': 0},'invalid'),
(True,{'battery_type': 'Lithium-ion', 'quantity': -2},'invalid'),
(True,{'battery_type': 'Lithium-ion', 'quantity': 2.5},'invalid')])
def test_battery_detail_validation(contains_battery, battery_details, expected_error):
  booking_data['contains_battery'] = contains_battery
  booking_data['battery_details'] = battery_details
  errors = validate_booking(booking_data)
  errors = [error for error in errors if 'battery' in error.lower()]
  if not errors:
    status = 'valid'
  else:
    status = 'invalid'
  assert status == expected_error