import streamlit as st
from app.booking import process_booking
from app.logging_config import setup_logger
from app.database import create_table, insert_booking, get_all_bookings, update_booking_status, delete_booking
import pandas as pd
import sqlite3
import json

#create the table
create_table()

# Initialize Session State
if 'booking_details' not in st.session_state:
    st.session_state['booking_details'] = None

if 'booking_status' not in st.session_state:
    st.session_state['booking_status'] = None

if 'booking_reference_id' not in st.session_state:
    st.session_state['booking_reference_id'] = None

if 'confirm_delete' not in st.session_state:
    st.session_state['confirm_delete'] = False

setup_logger()

# Application UI
st.title("AI Cargo Booking Assistant.")

st.write(
    "Takes user cargo booking request, validates the request "
    "and passes it further to human verification."
)

email_text = st.text_area(
    label="Enter your booking information.",
    height=200
)

button = st.button("Submit Booking")

# Process booking
if button:
    if email_text.strip():

        # Clear previous current-booking display
        # Issue: On validation error, it displayed old booking data so, we made it None
        st.session_state['booking_details'] = None
        st.session_state['booking_reference_id'] = None
        st.session_state['booking_status'] = None
        
        result = process_booking(email_text)

        if result['status'] == 'success':

            #add booking to the table
            try:
                insert_booking(
                        result['booking_data'],
                        result['booking_id'],
                        'Pending Review'
                    )
                #update the session variables
                st.session_state['booking_details'] = result['booking_data']
                st.session_state['booking_reference_id'] = result['booking_id']
                st.session_state['booking_status'] = None

            except sqlite3.IntegrityError as error:
                st.error(f"Unable to save booking: {error}")
            except sqlite3.DatabaseError as error:
                st.error(f"Database error: {error}")
            except Exception as error: 
                st.error(f"Unexpected error: {error}")

        elif result['status'] == 'validation_failed':
            st.session_state['booking_reference_id'] = result['booking_id']
            st.warning(result['clarification_email'])

            st.header(
                "Validation Details",
                divider="red",
                icon=":material/error:"
            )

            st.markdown(
                "\n".join(f"- {error}" for error in result['errors'])
            )

        elif result['status'] == 'extraction_failed':
            st.error(result['error'])

        else:
            st.write("Internal Server Error.")

    else:
        st.warning("Please enter the booking information.")


# Display Booking Reference ID
if st.session_state['booking_reference_id'] is not None:
    st.caption("Booking Reference ID")
    st.code(
        st.session_state['booking_reference_id'],
        language=None
    )


# Display Current Booking Details
if st.session_state['booking_details'] is not None:

    st.header(
        "Extracted Booking Details",
        divider="green",
        icon=":material/package_2:"
    )

    session_booking_data = st.session_state['booking_details']

    battery_status = (
        'Yes' if session_booking_data['contains_battery'] else 'No'
    )

    battery_details = (
        session_booking_data['battery_details']
        if session_booking_data['battery_details']
        else 'Not Applicable'
    )

    col1, col2 = st.columns(2)

    with col1:
        st.write("Origin:", session_booking_data['origin'])
        st.write("Destination:", session_booking_data['destination'])
        st.write("Cargo Type:", session_booking_data['cargo_type'])
        st.write("Weight (kg):", session_booking_data['weight_kg'])
        st.write("Departure Date:", session_booking_data['departure_date'])

    with col2:
        st.write("Contains battery:", battery_status)
        st.write("Battery details:", battery_details)

    # Approval Controls
    if st.session_state['booking_status'] is None:

        col3, col4 = st.columns(2)

        with col3:
            if st.button("Approve Booking"):

                # Update corresponding history record
                try:
                    update_booking_status(
                        st.session_state['booking_reference_id'],
                        'Approved'
                    )
                    st.session_state['booking_status'] = 'approved'

                    st.rerun()
                except ValueError as error:
                    st.warning(str(error))
                except sqlite3.DatabaseError as error:
                    st.error(f"Database error: {error}")
                except Exception as error:
                    st.error(f"Unexpected error: {error}")

        with col4:
            if st.button("Reject Booking"):

                # Update corresponding history record
                try:
                    update_booking_status(
                        st.session_state['booking_reference_id'],
                        'Rejected'
                    )
                    st.session_state['booking_status'] = 'rejected'

                    st.rerun()
                except ValueError as error:
                        st.warning(str(error))
                except sqlite3.DatabaseError as error:
                    st.error(f"Database error: {error}")
                except Exception as error:
                    st.error(f"Unexpected error: {error}")
                
                        

    else:
        if st.session_state['booking_status'] == 'approved':
            st.success("Booking approved.")

        elif st.session_state['booking_status'] == 'rejected':
            st.error("Booking rejected.")


# Display Booking History
st.header("Booking History")

booking_history = get_all_bookings()

col1, col2, col3, col4 = st.columns(4)

with col1:
    st.metric("Total Bookings", len(booking_history))

with col2:
    pending_reviews = [booking for booking in booking_history if booking[8] == 'Pending Review']
    st.metric("Pending Review", len(pending_reviews))

with col3:
    approved_bookings = [booking for booking in booking_history if booking[8] == 'Approved']
    st.metric("Approved", len(approved_bookings))

with col4:
    rejected_bookings = [booking for booking in booking_history if booking[8] == 'Rejected']
    st.metric("Rejected", len(rejected_bookings))

def clear_filters():
    st.session_state['search_booking'] = ""
    st.session_state['selected_status'] = "All"

col1, col2 = st.columns(2)

with col1:
    search_booking = st.text_input("Search Booking Reference ID",
                                   key="search_booking")

with col2:
    selected_status = st.selectbox(
        "Filter by Status",
        ["All", "Pending Review", "Approved", "Rejected"],
        key="selected_status"
    )

col1, col2 = st.columns(2)

st.button("Clear Filters", on_click=clear_filters)

# Filtering logic goes here
df_lists = []

for history in booking_history:

    status_matches = selected_status == "All" or history[8] == selected_status
    id_matches = search_booking.strip().lower() in history[0].lower() #if search box is empty "", it becomes "" in "something" 0 -> returns True
    if status_matches and id_matches:
        df_lists.append({
            "Booking ID": history[0],
            "Origin": history[1],
            "Destination": history[2],
            "Cargo Type": history[3],
            "Status": history[8]
        })


if df_lists:
    st.dataframe(df_lists, use_container_width=True)
else:
    st.info("No bookings match the selected filters.")

#user can select a booking to view before download
all_bookings = [booking[0] for booking in booking_history]

if all_bookings:
    selected_booking_id = st.selectbox(label="Select Booking ID", options=all_bookings)

    #returns first find
    selected_booking = next(
        booking for booking in booking_history
        if booking[0] == selected_booking_id
    )

    st.subheader("Selected Booking Details")
    battery_info = None
    if selected_booking[7] is not None:
        battery_info = json.loads(selected_booking[7])
    col1, col2 = st.columns(2)
    with col1:
        st.write("Origin:", selected_booking[1])
        st.write("Destination:", selected_booking[2])
        if battery_info:
            st.write("Battery Type: ", battery_info['battery_type'])
        
    with col2:
        st.write("Cargo Type:", selected_booking[3])
        st.write("Weight (kg):", selected_booking[4])

        if battery_info:
            st.write("Quantity: ", battery_info['quantity'])
    st.write("Booking Status:", selected_booking[8])

    #prevent user from deleting 'Approved' bookings
    if selected_booking[8] != 'Approved':
        if st.button("Delete Booking", key="delete_booking"):
            st.session_state['confirm_delete'] = True

    if st.session_state['confirm_delete']:
        st.warning("Are you sure you want to delete this booking?")
        col1, col2 = st.columns(2)

        with col1:
            if st.button("Confirm Delete"):
                try:
                    delete_booking(selected_booking_id)
                    st.session_state['confirm_delete'] = False
                    st.rerun()
                except ValueError as error:
                    st.warning(str(error))
                except sqlite3.DatabaseError as error:
                    st.error(f"Database error: {error}")
                except Exception as error:
                    st.error(f"Unexpected error: {error}")

        with col2:
            if st.button("Cancel"):
                st.session_state['confirm_delete'] = False
                st.rerun()

    if selected_booking[8] == 'Pending Review':
        col3, col4 = st.columns(2)
        with col3:
            if st.button("Approve Booking", key='select_approve'):
                try:
                    update_booking_status(selected_booking_id, "Approved")
                    st.rerun()
                except ValueError as error:
                    st.warning(str(error))
                except sqlite3.DatabaseError as error:
                    st.error(f"Database error: {error}")
                except Exception as error:
                    st.error(f"Unexpected error: {error}")

        with col4:
                if st.button("Reject Booking", key='select_reject'):
                    try:
                        update_booking_status(selected_booking_id, "Rejected")
                        st.rerun()
                    except ValueError as error:
                        st.warning(str(error))
                    except sqlite3.DatabaseError as error:
                        st.error(f"Database error: {error}")
                    except Exception as error:
                        st.error(f"Unexpected error: {error}")
                    
    else:
        if selected_booking[8] == 'Approved':
            st.success("This booking has been approved.")
        elif selected_booking[8] == 'Rejected':
            st.error("This booking has been rejected.")
        

    #allow user to download individual booking
    individual_booking = {
        "Booking ID": selected_booking[0],
        "Origin": selected_booking[1],
        "Destination": selected_booking[2],
        "Cargo Type": selected_booking[3],
        "Weight (kg)": selected_booking[4],
        "Departure Date": selected_booking[5],
        "Status": selected_booking[8],
        "Contains Battery": selected_booking[6],
        "Battery Details": selected_booking[7]
    }

    individual_df = pd.DataFrame([individual_booking])
    individual_csv = individual_df.to_csv(index=False)

    #allow user to download the entire booking data
    history_to_export = []
    for history in booking_history:
        history_to_export.append({
        "Booking ID": history[0],
        "Origin": history[1],
        "Destination": history[2],
        "Cargo Type": history[3],
        "Weight (kg)": history[4],
        "Departure Date": history[5],
        "Status": history[8],
        "Contains Battery": history[6],
        "Battery Details": history[7]
    })
    df = pd.DataFrame(history_to_export)
    csv_data = df.to_csv(index=False)

    col1, col2 = st.columns(2)

    with col1:
        st.download_button(
            label="Download Individual Booking",
            data=individual_csv,
            file_name=f"booking_{selected_booking_id}.csv",
            mime="text/csv"
        )

    with col2:
        st.download_button(
            label="Download Booking History",
            data=csv_data,
            file_name="booking_history.csv",
            mime="text/csv"
        )
else:
    st.info("No bookings available. Submit a booking to get started.")