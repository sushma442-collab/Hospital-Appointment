import streamlit as st
import requests
import pandas as pd
from datetime import date, time

# -------------------------------------------------
# Page configuration
# -------------------------------------------------
st.set_page_config(
    page_title="CarePlus | Hospital Appointment System",
    page_icon="🏥",
    layout="wide",
    initial_sidebar_state="expanded",
)

API_URL = "https://hospital-appointment-x31p.onrender.com"

# -------------------------------------------------
# Styling
# -------------------------------------------------
st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Manrope:wght@400;500;600;700;800&display=swap');

    html, body, [class*="css"] {
        font-family: 'DM Sans', sans-serif;
    }
    .stApp {
        background: #f4f8fc;
    }
    [data-testid="stSidebar"] {
        background: linear-gradient(180deg, #092f55 0%, #0b4774 100%);
    }
    [data-testid="stSidebar"] * {
        color: #ffffff !important;
    }
    [data-testid="stSidebar"] .stSelectbox label {
        color: #dcecf8 !important;
    }
    .brand {
        font-family: 'Manrope', sans-serif;
        font-size: 25px;
        font-weight: 800;
        color: #ffffff;
        margin: 4px 0 2px 0;
    }
    .brand-sub {
        color: #c7e2f5;
        font-size: 12px;
        margin-bottom: 24px;
    }
    .hero {
        background: linear-gradient(110deg, rgba(5, 45, 80, .96), rgba(14, 112, 153, .82)),
                    url('https://images.unsplash.com/photo-1519494026892-80bbd2d6fd0d?auto=format&fit=crop&w=1600&q=85');
        background-size: cover;
        background-position: center;
        border-radius: 22px;
        padding: 38px 40px;
        color: white;
        margin: 8px 0 24px 0;
    }
    .hero h1 {
        color: white;
        font-family: 'Manrope', sans-serif;
        font-size: 34px;
        line-height: 1.2;
        margin: 0 0 10px 0;
    }
    .hero p {
        color: #e6f4fb;
        font-size: 16px;
        max-width: 620px;
        margin-bottom: 0;
    }
    .eyebrow {
        color: #a9e4f5;
        font-size: 12px;
        font-weight: 700;
        letter-spacing: 2px;
        text-transform: uppercase;
        margin-bottom: 10px;
    }
    .section-title {
        color: #123b5a;
        font-family: 'Manrope', sans-serif;
        font-size: 24px;
        font-weight: 800;
        margin: 8px 0 4px 0;
    }
    .section-subtitle {
        color: #647b8d;
        font-size: 14px;
        margin-bottom: 18px;
    }
    .info-card {
        background: #ffffff;
        border: 1px solid #e2edf5;
        border-radius: 16px;
        padding: 18px 20px;
        min-height: 112px;
        box-shadow: 0 5px 18px rgba(24, 70, 105, .045);
    }
    .info-label {
        color: #6b8192;
        font-size: 13px;
        font-weight: 600;
    }
    .info-value {
        color: #123b5a;
        font-family: 'Manrope', sans-serif;
        font-size: 30px;
        font-weight: 800;
        margin-top: 6px;
    }
    .feature-card {
        background: #ffffff;
        border: 1px solid #e2edf5;
        border-radius: 16px;
        padding: 18px;
        min-height: 145px;
        box-shadow: 0 5px 18px rgba(24, 70, 105, .04);
    }
    .feature-icon {
        font-size: 27px;
        margin-bottom: 8px;
    }
    .feature-title {
        color: #123b5a;
        font-size: 16px;
        font-weight: 700;
        margin-bottom: 5px;
    }
    .feature-text {
        color: #6b8192;
        font-size: 13px;
    }
    div.stButton > button, div.stFormSubmitButton > button {
        background: #087eaa;
        color: white;
        border: 0;
        border-radius: 10px;
        font-weight: 700;
        padding: 9px 18px;
    }
    div.stButton > button:hover, div.stFormSubmitButton > button:hover {
        background: #075f83;
        color: white;
        border: 0;
    }
    div[data-testid="stForm"] {
        background: #ffffff;
        border: 1px solid #e2edf5;
        border-radius: 16px;
        padding: 22px;
    }
    .small-note {
        color: #71879a;
        font-size: 12px;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

# -------------------------------------------------
# API helper functions
# -------------------------------------------------
def api_request(method, endpoint, **kwargs):
    """Send a request to the FastAPI backend and show useful errors."""
    try:
        response = requests.request(
            method,
            f"{API_URL}{endpoint}",
            timeout=30,
            **kwargs,
        )
        if not response.ok:
            try:
                detail = response.json().get("detail", response.text)
            except ValueError:
                detail = response.text
            st.error(f"Backend error ({response.status_code}): {detail}")
            return None

        if response.status_code == 204 or not response.content:
            return {"message": "Request completed successfully."}

        return response.json()

    except requests.exceptions.ConnectionError:
        st.error(
            "Cannot connect to the hospital backend. Please check that the "
            "FastAPI service is running on Render."
        )
    except requests.exceptions.Timeout:
        st.error(
            "The backend is taking too long to respond. If this is the first "
            "request, wait a little and try again."
        )
    except requests.exceptions.RequestException as exc:
        st.error(f"Request failed: {exc}")
    except ValueError:
        st.error("The backend returned a response that was not valid JSON.")

    return None


def show_table(data, id_name):
    if not data:
        st.info("No records found yet.")
        return

    if isinstance(data, dict):
        df = pd.DataFrame.from_dict(data, orient="index")
        df.index.name = id_name
        df = df.reset_index()
    elif isinstance(data, list):
        df = pd.DataFrame(data)
    else:
        st.info("No records available to display.")
        return

    st.dataframe(df, use_container_width=True, hide_index=True)


def get_count(data):
    if isinstance(data, (dict, list)):
        return len(data)
    return 0


def page_heading(title, subtitle):
    st.markdown(f'<div class="section-title">{title}</div>', unsafe_allow_html=True)
    st.markdown(f'<div class="section-subtitle">{subtitle}</div>', unsafe_allow_html=True)


# -------------------------------------------------
# Sidebar navigation
# -------------------------------------------------
with st.sidebar:
    st.markdown('<div class="brand">✚ CarePlus</div>', unsafe_allow_html=True)
    st.markdown(
        '<div class="brand-sub">HOSPITAL APPOINTMENT PORTAL</div>',
        unsafe_allow_html=True,
    )
    st.markdown("---")
    menu = st.radio(
        "NAVIGATION",
        [
            "Dashboard",
            "Add Patient",
            "View Patients",
            "Add Doctor",
            "View Doctors",
            "Book Appointment",
            "View Appointments",
            "Cancel Appointment",
        ],
        label_visibility="visible",
    )
    st.markdown("---")
    st.caption("Your health, our priority.")
    st.caption("CarePlus Hospital Management")

# -------------------------------------------------
# Common page banner
# -------------------------------------------------
st.markdown(
    """
    <div class="hero">
        <div class="eyebrow">WELCOME TO CAREPLUS</div>
        <h1>Healthcare made simpler.</h1>
        <p>Manage patients, connect with doctors and organize appointments
        through one simple hospital portal.</p>
    </div>
    """,
    unsafe_allow_html=True,
)

# -------------------------------------------------
# 1. Dashboard
# -------------------------------------------------
if menu == "Dashboard":
    page_heading("Overview dashboard", "A quick view of your hospital activity.")

    patients = api_request("GET", "/patients")
    doctors = api_request("GET", "/doctors")
    appointments = api_request("GET", "/appointments")

    if patients is not None and doctors is not None and appointments is not None:
        c1, c2, c3 = st.columns(3)
        with c1:
            st.markdown(
                f'<div class="info-card"><div class="info-label">👥 TOTAL PATIENTS</div>'
                f'<div class="info-value">{get_count(patients)}</div></div>',
                unsafe_allow_html=True,
            )
        with c2:
            st.markdown(
                f'<div class="info-card"><div class="info-label">🩺 TOTAL DOCTORS</div>'
                f'<div class="info-value">{get_count(doctors)}</div></div>',
                unsafe_allow_html=True,
            )
        with c3:
            st.markdown(
                f'<div class="info-card"><div class="info-label">📅 TOTAL APPOINTMENTS</div>'
                f'<div class="info-value">{get_count(appointments)}</div></div>',
                unsafe_allow_html=True,
            )

        st.write("")
        page_heading("Quick actions", "Choose a task from the navigation menu.")
        f1, f2, f3 = st.columns(3)
        with f1:
            st.markdown(
                '<div class="feature-card"><div class="feature-icon">🧑‍⚕️</div>'
                '<div class="feature-title">Patient records</div>'
                '<div class="feature-text">Register and view patient information.</div></div>',
                unsafe_allow_html=True,
            )
        with f2:
            st.markdown(
                '<div class="feature-card"><div class="feature-icon">👨‍⚕️</div>'
                '<div class="feature-title">Doctor directory</div>'
                '<div class="feature-text">Maintain doctor details and specializations.</div></div>',
                unsafe_allow_html=True,
            )
        with f3:
            st.markdown(
                '<div class="feature-card"><div class="feature-icon">🗓️</div>'
                '<div class="feature-title">Appointments</div>'
                '<div class="feature-text">Book, review and cancel appointments.</div></div>',
                unsafe_allow_html=True,
            )

        st.write("")
        page_heading("Recent appointments", "The latest appointment records from the backend.")
        if appointments:
            show_table(appointments, "Appointment ID")
        else:
            st.info("No appointments have been booked yet.")

# -------------------------------------------------
# 2. Add Patient
# -------------------------------------------------
elif menu == "Add Patient":
    page_heading("Register a patient", "Enter the patient's details to create a record.")
    with st.form("patient_form", clear_on_submit=True):
        left, right = st.columns(2)
        with left:
            patient_id = st.number_input("Patient ID", min_value=1, step=1)
            name = st.text_input("Full name")
            age = st.number_input("Age", min_value=1, max_value=120, step=1)
        with right:
            gender = st.selectbox("Gender", ["Female", "Male", "Other"])
            phone = st.text_input("10-digit phone number", max_chars=10)

        submitted = st.form_submit_button("➕ Add patient", use_container_width=True)
        if submitted:
            if not name.strip() or not phone.strip():
                st.warning("Please enter the patient's name and phone number.")
            elif not phone.isdigit() or len(phone) != 10:
                st.warning("Please enter a valid 10-digit phone number.")
            else:
                result = api_request(
                    "POST",
                    f"/patients/{int(patient_id)}",
                    params={
                        "name": name.strip(),
                        "age": int(age),
                        "gender": gender,
                        "phone": phone,
                    },
                )
                if result:
                    st.success(result.get("message", "Patient added successfully."))

# -------------------------------------------------
# 3. View Patients
# -------------------------------------------------
elif menu == "View Patients":
    page_heading("Patient directory", "Review the patient records saved in the system.")
    if st.button("↻ Refresh patient list"):
        st.rerun()
    patients = api_request("GET", "/patients")
    if patients is not None:
        st.caption(f"Total patient records: {get_count(patients)}")
        show_table(patients, "Patient ID")

# -------------------------------------------------
# 4. Add Doctor
# -------------------------------------------------
elif menu == "Add Doctor":
    page_heading("Add a doctor", "Create a doctor profile for appointment booking.")
    with st.form("doctor_form", clear_on_submit=True):
        left, right = st.columns(2)
        with left:
            doctor_id = st.number_input("Doctor ID", min_value=1, step=1)
            name = st.text_input("Doctor name")
            specialization = st.selectbox(
                "Specialization",
                [
                    "Cardiology",
                    "Dermatology",
                    "Orthopedics",
                    "Neurology",
                    "Pediatrics",
                    "General Physician",
                ],
            )
        with right:
            experience = st.number_input("Experience (years)", min_value=0, step=1)
            fee = st.number_input("Consultation fee (₹)", min_value=0.0, step=50.0)

        submitted = st.form_submit_button("➕ Add doctor", use_container_width=True)
        if submitted:
            if not name.strip():
                st.warning("Please enter the doctor's name.")
            else:
                result = api_request(
                    "POST",
                    f"/doctors/{int(doctor_id)}",
                    params={
                        "name": name.strip(),
                        "specialization": specialization,
                        "experience": int(experience),
                        "fee": float(fee),
                    },
                )
                if result:
                    st.success(result.get("message", "Doctor added successfully."))

# -------------------------------------------------
# 5. View Doctors
# -------------------------------------------------
elif menu == "View Doctors":
    page_heading("Our doctors", "Browse the doctors registered in the hospital.")
    doctors = api_request("GET", "/doctors")
    if doctors is not None:
        if doctors:
            doctor_items = list(doctors.items()) if isinstance(doctors, dict) else []
            if doctor_items:
                for start in range(0, len(doctor_items), 3):
                    cols = st.columns(3)
                    for col, (doctor_id, doctor) in zip(cols, doctor_items[start:start + 3]):
                        with col:
                            st.markdown(
                                '<div class="feature-card"><div class="feature-icon">🩺</div>'
                                f'<div class="feature-title">{doctor.get("name", "Doctor")}</div>'
                                f'<div class="feature-text">{doctor.get("specialization", "Specialist")}</div>'
                                f'<div class="feature-text">Experience: {doctor.get("experience", "—")} years</div>'
                                f'<div class="feature-text">Consultation fee: ₹{doctor.get("fee", "—")}</div>'
                                f'<div class="feature-text">Doctor ID: {doctor_id}</div></div>',
                                unsafe_allow_html=True,
                            )
            else:
                show_table(doctors, "Doctor ID")
        else:
            st.info("No doctors have been added yet.")

# -------------------------------------------------
# 6. Book Appointment
# -------------------------------------------------
elif menu == "Book Appointment":
    page_heading("Book an appointment", "Choose a patient, doctor and a convenient time.")
    patients = api_request("GET", "/patients")
    doctors = api_request("GET", "/doctors")

    if patients is not None and doctors is not None:
        if not patients:
            st.warning("Please add a patient before booking an appointment.")
        elif not doctors:
            st.warning("Please add a doctor before booking an appointment.")
        else:
            patient_options = {
                f'{pid} - {patient.get("name", "Patient")}': int(pid)
                for pid, patient in patients.items()
            }
            doctor_options = {
                f'{did} - {doctor.get("name", "Doctor")} ({doctor.get("specialization", "Specialist")})': int(did)
                for did, doctor in doctors.items()
            }

            with st.form("appointment_form", clear_on_submit=True):
                appointment_id = st.number_input("Appointment ID", min_value=1, step=1)
                selected_patient = st.selectbox("Select patient", list(patient_options.keys()))
                selected_doctor = st.selectbox("Select doctor", list(doctor_options.keys()))
                col1, col2 = st.columns(2)
                with col1:
                    appointment_date = st.date_input(
                        "Appointment date",
                        value=date.today(),
                        min_value=date.today(),
                    )
                with col2:
                    appointment_time = st.time_input(
                        "Appointment time",
                        value=time(10, 0),
                    )

                submitted = st.form_submit_button("📅 Confirm appointment", use_container_width=True)
                if submitted:
                    result = api_request(
                        "POST",
                        f"/appointments/{int(appointment_id)}",
                        params={
                            "patient_id": patient_options[selected_patient],
                            "doctor_id": doctor_options[selected_doctor],
                            "appointment_date": appointment_date.isoformat(),
                            "appointment_time": appointment_time.strftime("%H:%M"),
                        },
                    )
                    if result:
                        st.success(result.get("message", "Appointment booked successfully."))

# -------------------------------------------------
# 7. View Appointments
# -------------------------------------------------
elif menu == "View Appointments":
    page_heading("Appointment schedule", "View the appointments recorded in the system.")
    appointments = api_request("GET", "/appointments")
    if appointments is not None:
        st.caption(f"Total appointments: {get_count(appointments)}")
        show_table(appointments, "Appointment ID")

# -------------------------------------------------
# 8. Cancel Appointment
# -------------------------------------------------
elif menu == "Cancel Appointment":
    page_heading("Cancel an appointment", "Select an active booking that needs to be cancelled.")
    appointments = api_request("GET", "/appointments")

    if appointments is not None:
        if isinstance(appointments, dict):
            active_appointments = {
                aid: appointment
                for aid, appointment in appointments.items()
                if str(appointment.get("status", "")).lower() == "booked"
            }
        else:
            active_appointments = {}

        if not active_appointments:
            st.info("There are no active booked appointments to cancel.")
        else:
            selected_id = st.selectbox(
                "Select appointment ID",
                list(active_appointments.keys()),
                format_func=lambda aid: (
                    f'{aid} — Patient {active_appointments[aid].get("patient_id", "")}, '
                    f'Doctor {active_appointments[aid].get("doctor_id", "")}'
                ),
            )
            st.markdown("**Selected appointment details**")
            st.json(active_appointments[selected_id])

            if st.button("Cancel selected appointment", type="primary"):
                result = api_request("DELETE", f"/appointments/{selected_id}")
                if result:
                    st.success(result.get("message", "Appointment cancelled successfully."))
                    st.rerun()

# -------------------------------------------------
# Footer
# -------------------------------------------------
st.markdown("---")
st.markdown(
    '<div class="small-note">CarePlus Hospital Appointment Portal · '
    'For demonstration and learning purposes</div>',
    unsafe_allow_html=True,
)
       
