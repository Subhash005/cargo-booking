from app.logging_config import setup_logger
from app.booking import process_booking
import app.booking
import pytest
import datetime

def get_fake_booking_data(origin="Hyderabad", destination="Frankfurt", cargo_type="General Cargo",
                          weight_kg=500, depature_date="2027-01-15",contains_battery=False, battery_details=None,
                          error=None):
    return {
        "booking_data": {
            "origin": origin,
            "destination": destination,
            "cargo_type": cargo_type,
            "weight_kg": weight_kg,
            "departure_date": depature_date,
            "contains_battery": contains_battery,
            "battery_details": battery_details
        },
        "error": error
    }

def make_fake_extract_booking(fake_response):

    def fake_extract_booking(email_text, booking_logger):
        return fake_response

    return fake_extract_booking 


#TEST FUNCTIONS ARE BELOW

#SUCCESSFUL BOOKING
def test_process_booking(monkeypatch):

    fake_response = get_fake_booking_data()

    fake_extract_booking = make_fake_extract_booking(fake_response)

    # Replace the real extraction function with our fake function
    monkeypatch.setattr(
        app.booking,
        "extract_booking",
        fake_extract_booking
    )

    # Call the REAL process_booking function
    result = process_booking("sample email")

    # Verify the result
    assert result['message'] == "Booking is ready for human review."

#FOR ORIGIN
#EACH PARAMETER SENDS IT'S OWN BOOKING DATA.
@pytest.mark.parametrize("origin,expected_error",[('Mumbai',"Booking is ready for human review."),
('Delhi',"Booking is ready for human review."),
('Hyderabad',"Booking is ready for human review."),
('Frankfurt',"Origin and destination cannot be the same."),
('London Heathrow',"Booking is ready for human review."),
('Paris','Unsupported origin airport'),
('', 'Origin cannot be null.'),
(None,'Origin cannot be null.')])
def test_origin_validation(monkeypatch, origin, expected_error):

    fake_response = get_fake_booking_data(origin=origin, destination='Frankfurt')
    
    fake_extract_booking = make_fake_extract_booking(fake_response)

    # Replace the real extraction function with our fake function
    monkeypatch.setattr(
        app.booking,
        "extract_booking",
        fake_extract_booking
    )

    # Call the REAL process_booking function
    result = process_booking("sample email")

    # Verify the result
    assert expected_error in str(result)

#FOR EXTRACTION FAILURE
def test_extraction_failure(monkeypatch):

    fake_response = get_fake_booking_data(error='Authentication Failed')
    
    fake_extract_booking = make_fake_extract_booking(fake_response)

    # Replace the real extraction function with our fake function
    monkeypatch.setattr(
        app.booking,
        "extract_booking",
        fake_extract_booking
    )

    # Call the REAL process_booking function
    result = process_booking("sample email") 
    # Verify the result
    assert result['error'] == 'Authentication Failed'

#FOR WEIGHT
@pytest.mark.parametrize("weight_kg,expected_error",[(0,"Weight must be greater than 0"),
                                                     (500, "Booking is ready for human review."),
                                                     (100, "Booking is ready for human review."),
                                                     (-10,"Weight must be greater than 0"),
                                                     (None,"Weight cannot be null.")])
def test_weight_validation(monkeypatch,weight_kg, expected_error):

    fake_response = get_fake_booking_data(weight_kg=weight_kg)
    
    
    fake_extract_booking = make_fake_extract_booking(fake_response)



    # Replace the real extraction function with our fake function
    monkeypatch.setattr(
        app.booking,
        "extract_booking",
        fake_extract_booking
    )

    # Call the REAL process_booking function
    result = process_booking("sample email")

    # Verify the result
    assert expected_error in str(result)

#FOR DESTINATION

@pytest.mark.parametrize("destination,expected_error",[('Mumbai',"Booking is ready for human review."),
                                                       ('Delhi',"Booking is ready for human review."),
                                                       ('Hyderabad',"Origin and destination cannot be the same."),
                                                       ('Frankfurt',"Booking is ready for human review."),
                                                       ('London Heathrow',"Booking is ready for human review."),
                                                       ('Paris',"Unsupported destination airport."),
                                                       ('',"Destination cannot be null."),
                                                       (None,"Destination cannot be null.")])
def test_destination_validation(monkeypatch, destination, expected_error):

    fake_response = get_fake_booking_data(destination=destination)
    fake_extract_booking = make_fake_extract_booking(fake_response)

    # Replace the real extraction function with our fake function
    monkeypatch.setattr(
        app.booking,
        "extract_booking",
        fake_extract_booking
    )

    # Call the REAL process_booking function
    result = process_booking("sample email")

    # Verify the result
    assert expected_error in str(result)


#CARGO TEST
@pytest.mark.parametrize("cargo_type,expected_error",[("Electronics","Booking is ready for human review."),
                                                      ("General Cargo","Booking is ready for human review."),
                                                      ('Perishable Goods',"Booking is ready for human review."),
                                                      ('Dangerous Goods',"Booking is ready for human review."),
                                                      ('Furniture',"Unsupported cargo type."),
                                                      (None,"Cargo type cannot be null.")])
def test_cargo_type_validation(monkeypatch, cargo_type, expected_error):
    fake_response = get_fake_booking_data(cargo_type=cargo_type)

    fake_extract_booking = make_fake_extract_booking(fake_response)

    monkeypatch.setattr(app.booking,'extract_booking',fake_extract_booking)

    result = process_booking('sample email')

    assert expected_error in str(result)

#DEPATURE DATE TESTS

@pytest.mark.parametrize("depature_date,expected_error",[('2027-02-15',"Booking is ready for human review."),
                                                        ((datetime.date.today()-datetime.timedelta(days=1)).strftime('%Y-%m-%d'),"Departure date must be a future date."),
                                                        (datetime.date.today().strftime('%Y-%m-%d'),"Departure date must be a future date."),
                                                        ('15-01-2027',"Invalid date format. Use YYYY-MM-DD."),
                                                        (None,"Departure date cannot be null.")])
def test_departure_date_validation(monkeypatch, depature_date, expected_error):

    fake_response = get_fake_booking_data(depature_date=depature_date)

    fake_extract_booking = make_fake_extract_booking(fake_response)

    monkeypatch.setattr(app.booking,'extract_booking',fake_extract_booking)

    result = process_booking('sample email')

    assert expected_error in str(result)   

#BATTERY TESTS
@pytest.mark.parametrize("contains_battery,battery_details,expected_error",[(True,{'battery_type': 'lithium-ion', 'quantity': 5},"Booking is ready for human review."),
                                                                            (False,None,"Booking is ready for human review."),
                                                                            (None,None,"Battery information cannot be null.")])
def test_battery_validation(monkeypatch, contains_battery, battery_details, expected_error):

    fake_response = get_fake_booking_data(contains_battery=contains_battery, battery_details=battery_details)

    fake_extract_booking = make_fake_extract_booking(fake_response)

    monkeypatch.setattr(app.booking,'extract_booking',fake_extract_booking)

    result = process_booking('sample email')

    assert expected_error in str(result) 

#BATTERY DETAILS TESTS

@pytest.mark.parametrize("contains_battery,battery_details,expected_error",[(True,None,"Battery details cannot be null."),
                                                                            (True,{'battery_type': None, 'quantity': 5},"Both battery_type and quantity must exist."),
                                                                            (True,{'battery_type': '', 'quantity': 5},"Both battery_type and quantity must exist."),
                                                                            (True,{'battery_type': 'Lithium-ion', 'quantity': None},"Both battery_type and quantity must exist."),
                                                                            (True,{'battery_type': 'Lithium-ion', 'quantity': 5},"Booking is ready for human review."),
                                                                            (True,{'battery_type': 'Lithium-ion', 'quantity': 0},"Battery quantity must be positive integer greater than 0."),
                                                                            (True,{'battery_type': 'Lithium-ion', 'quantity': -2},"Battery quantity must be positive integer greater than 0."),
                                                                            (True,{'battery_type': 'Lithium-ion', 'quantity': 2.5},"Battery quantity must be positive integer greater than 0.")])
def test_battery_detail_validation(monkeypatch, contains_battery, battery_details, expected_error):   
    fake_response = get_fake_booking_data(contains_battery=contains_battery, battery_details=battery_details)

    fake_extract_booking = make_fake_extract_booking(fake_response)

    monkeypatch.setattr(app.booking,'extract_booking',fake_extract_booking)

    result = process_booking('sample email')

    assert expected_error in str(result) 