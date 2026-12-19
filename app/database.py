import sqlite3
import json

#create a database connection function
def get_connection():
    connection = sqlite3.connect("cargo_bookings.db")
    return connection

#create a table initialization function
def create_table():
    #create a connection and a cursor
    connection = get_connection()
    cursor = connection.cursor()

    #create a table
    try:
        cursor.execute("""
                CREATE TABLE IF NOT EXISTS bookings (
                    booking_id TEXT PRIMARY KEY,
                    origin TEXT,
                    destination TEXT,
                    cargo_type TEXT,
                    weight_kg REAL,
                    departure_date TEXT,
                    contains_battery INTEGER,
                    battery_details TEXT,
                    status TEXT
                )
                """)
        #save the changes
        connection.commit()
    except Exception:
        connection.rollback()
        raise

    finally:
        #close the connection
        connection.close()

#function to insert bookings
def insert_booking(booking_data, booking_id, status):
    connection = get_connection()
    cursor = connection.cursor()
    #insert the booking
    try:
        booking_data['battery_details'] = json.dumps(booking_data['battery_details'])
        cursor.execute("""
        INSERT INTO bookings (
            booking_id,
            origin,
            destination,
            cargo_type,
            weight_kg,
            departure_date,
            contains_battery,
            battery_details,
            status
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            booking_id,
            booking_data['origin'],
            booking_data['destination'],
            booking_data['cargo_type'],
            booking_data['weight_kg'],
            booking_data['departure_date'],
            booking_data['contains_battery'],
            booking_data['battery_details'],
            status
        ))
        #commit the booking
        connection.commit()

    except Exception:
        connection.rollback() #clean up the uncommitted transaction
        raise

    
    finally:
        connection.close()

#function to retrive all bookings
def get_all_bookings():
    connection = get_connection()
    cursor = connection.cursor()
    try:
        cursor.execute("SELECT * FROM bookings")
        bookings = cursor.fetchall()
        return bookings
    finally:
        connection.close()
    

#update booking status
def update_booking_status(booking_id, status):
    connection = get_connection()
    cursor = connection.cursor()
    try:
        cursor.execute(
        "UPDATE bookings SET status = ? WHERE booking_id = ?",
        (status, booking_id)
        )
        #if try to update non existent row
        if cursor.rowcount == 0:
            raise ValueError("Booking ID not found.")
        connection.commit()
    except Exception:
        connection.rollback()
        raise
    finally:
        connection.close()

#delete booking
def delete_booking(booking_id):
    connection = get_connection()
    cursor = connection.cursor()
    try:
        cursor.execute(
                "DELETE FROM bookings WHERE booking_id = ?",
                (booking_id,)
            )
        #if try to delete non existent row
        if cursor.rowcount == 0:
            raise ValueError("Booking ID not found.")
        connection.commit()
    except Exception:
        connection.rollback()
        raise
    finally:
        connection.close()