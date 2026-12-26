
import streamlit as st
import requests
import pandas as pd
from datetime import date, time

# -------------------------------
# Configuration
# -------------------------------

API_URL = "https://hospital-appointment-x31p.onrender.com"

st.set_page_config(
    page_title="Hospital Appointment System",
    page_icon="🏥",
    layout="wide"
)

# -------------------------------
# Helper function
# -------------------------------

def api_request(method, endpoint, **kwargs):
    try:
        response = requests.request(
            method,
            f"{API_URL}{endpoint}",
            timeout=10,
            **kwargs
        )
        response.raise_for_status()
        return response.json()

    except requests.exceptions.ConnectionError:
        st.error("Cannot connect to FastAPI. Please start your backend.")
    except requests.exceptions.Timeout:
        st.error("Backend request timed out.")
    except requests.exceptions.HTTPError as e:
        st.error(f"API error: {e}")
    except requests.exceptions.RequestException as e:
        st.error(f"Request failed: {e}")

    return None


def show_table(data, id_name):
    if not data:
        st.info("No records found.")
        return

    df = pd.DataFrame.from_dict(data, orient="index")
    df.index.name = id_name
    df = df.reset_index()

    st.dataframe(df, use_container_width=True, hide_index=True)


# -------------------------------
# Sidebar Menu
# -------------------------------

st.sidebar.title("🏥 Hospital Management")

menu = st.sidebar.selectbox(
    "Choose an Operation",
    [
        "Dashboard",
        "Add Patient",
        "View Patients",
        "Add Doctor",
        "View Doctors",
        "Book Appointment",
        "View Appointments",
        "Cancel Appointment"
    ]
)

st.title("🏥 Hospital Appointment Booking System")

# -------------------------------
# 1. Dashboard
# -------------------------------

if menu == "Dashboard":

    st.header("Dashboard")

    patients = api_request("GET", "/patients")
    doctors = api_request("GET", "/doctors")
    appointments = api_request("GET", "/appointments")

    if patients is not None and doctors is not None and appointments is not None:

        col1, col2, col3 = st.columns(3)

        col1.metric("Total Patients", len(patients))
        col2.metric("Total Doctors", len(doctors))
        col3.metric("Total Appointments", len(appointments))

        st.subheader("Recent Appointments")

        if appointments:
            show_table(appointments, "Appointment ID")
        else:
            st.info("No appointments available.")


# -------------------------------
# 2. Add Patient
# -------------------------------

elif menu == "Add Patient":

    st.header("Add New Patient")

    with st.form("patient_form"):

        patient_id = st.number_input(
            "Patient ID",
            min_value=1,
            step=1
        )

        name = st.text_input("Patient Name")

        age = st.number_input(
            "Age",
            min_value=1,
            max_value=120,
            step=1
        )

        gender = st.selectbox(
            "Gender",
            ["Male", "Female", "Other"]
        )

        phone = st.text_input("Phone Number")

        submit = st.form_submit_button("Add Patient")

        if submit:

            if not name.strip() or not phone.strip():
                st.warning("Please enter patient name and phone number.")

            elif not phone.isdigit() or len(phone) != 10:
                st.warning("Enter a valid 10-digit phone number.")

            else:
                result = api_request(
                    "POST",
                    f"/patients/{int(patient_id)}",
                    params={
                        "name": name.strip(),
                        "age": int(age),
                        "gender": gender,
                        "phone": phone
                    }
                )

                if result:
                    st.success(result["message"])


# -------------------------------
# 3. View Patients
# -------------------------------

elif menu == "View Patients":

    st.header("Patient Details")

    patients = api_request("GET", "/patients")

    if patients is not None:
        show_table(patients, "Patient ID")


# -------------------------------
# 4. Add Doctor
# -------------------------------

elif menu == "Add Doctor":

    st.header("Add New Doctor")

    with st.form("doctor_form"):

        doctor_id = st.number_input(
            "Doctor ID",
            min_value=1,
            step=1
        )

        name = st.text_input("Doctor Name")

        specialization = st.selectbox(
            "Specialization",
            [
                "Cardiology",
                "Dermatology",
                "Orthopedics",
                "Neurology",
                "Pediatrics",
                "General Physician"
            ]
        )

        experience = st.number_input(
            "Experience (Years)",
            min_value=0,
            step=1
        )

        fee = st.number_input(
            "Consultation Fee",
            min_value=0.0,
            step=50.0
        )

        submit = st.form_submit_button("Add Doctor")

        if submit:

            if not name.strip():
                st.warning("Please enter doctor name.")

            else:
                result = api_request(
                    "POST",
                    f"/doctors/{int(doctor_id)}",
                    params={
                        "name": name.strip(),
                        "specialization": specialization,
                        "experience": int(experience),
                        "fee": float(fee)
                    }
                )

                if result:
                    st.success(result["message"])


# -------------------------------
# 5. View Doctors
# -------------------------------

elif menu == "View Doctors":

    st.header("Doctor Details")

    doctors = api_request("GET", "/doctors")

    if doctors is not None:
        show_table(doctors, "Doctor ID")


# -------------------------------
# 6. Book Appointment
# -------------------------------

elif menu == "Book Appointment":

    st.header("Book New Appointment")

    patients = api_request("GET", "/patients")
    doctors = api_request("GET", "/doctors")

    if patients is not None and doctors is not None:

        if not patients:
            st.warning("Please add a patient first.")

        elif not doctors:
            st.warning("Please add a doctor first.")

        else:

            patient_options = {
                f"{pid} - {p['name']}": int(pid)
                for pid, p in patients.items()
            }

            doctor_options = {
                f"{did} - {d['name']} ({d['specialization']})": int(did)
                for did, d in doctors.items()
            }

            with st.form("appointment_form"):

                appointment_id = st.number_input(
                    "Appointment ID",
                    min_value=1,
                    step=1
                )

                selected_patient = st.selectbox(
                    "Select Patient",
                    list(patient_options.keys())
                )

                selected_doctor = st.selectbox(
                    "Select Doctor",
                    list(doctor_options.keys())
                )

                appointment_date = st.date_input(
                    "Appointment Date",
                    min_value=date.today()
                )

                appointment_time = st.time_input(
                    "Appointment Time",
                    value=time(10, 0)
                )

                submit = st.form_submit_button("Book Appointment")

                if submit:

                    result = api_request(
                        "POST",
                        f"/appointments/{int(appointment_id)}",
                        params={
                            "patient_id": patient_options[selected_patient],
                            "doctor_id": doctor_options[selected_doctor],
                            "appointment_date": appointment_date.isoformat(),
                            "appointment_time": appointment_time.strftime("%H:%M")
                        }
                    )

                    if result:
                        st.success(result["message"])


# -------------------------------
# 7. View Appointments
# -------------------------------

elif menu == "View Appointments":

    st.header("Appointment Details")

    appointments = api_request("GET", "/appointments")

    if appointments is not None:
        show_table(appointments, "Appointment ID")


# -------------------------------
# 8. Cancel Appointment
# -------------------------------

elif menu == "Cancel Appointment":

    st.header("Cancel Appointment")

    appointments = api_request("GET", "/appointments")

    if appointments is not None:

        active_appointments = {
            aid: appointment
            for aid, appointment in appointments.items()
            if appointment["status"] == "Booked"
        }

        if not active_appointments:

            st.info("No active appointments to cancel.")

        else:

            selected_id = st.selectbox(
                "Select Appointment ID",
                list(active_appointments.keys())
            )

            st.write(
                "Appointment Details:",
                active_appointments[selected_id]
            )

            if st.button("Cancel Appointment"):

                result = api_request(
                    "DELETE",
                    f"/appointments/{selected_id}"
                )

                if result:
                    st.success(result["message"])
                    st.rerun()
