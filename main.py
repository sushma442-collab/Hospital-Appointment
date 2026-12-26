
from fastapi import FastAPI, HTTPException
from datetime import datetime, date

app = FastAPI(
    title="Hospital Appointment Booking System",
    description="API for managing patients, doctors and appointments",
    version="1.0"
)

# ==================================
# TEMPORARY DATA STORAGE
# ==================================

patients = {}

doctors = {}

appointments = {}


# ==================================
# HOME API
# ==================================

@app.get("/")
def home():
    return {
        "message": "Welcome to Hospital Appointment Booking System",
        "status": "Running"
    }


# ==================================
# PATIENT MANAGEMENT
# ==================================

# Add Patient

@app.post("/patients/{patient_id}")
def add_patient(
    patient_id: int,
    name: str,
    age: int,
    gender: str,
    phone: str
):

    if patient_id in patients:
        raise HTTPException(
            status_code=400,
            detail="Patient already exists"
        )

    if not name.strip():
        raise HTTPException(
            status_code=400,
            detail="Patient name is required"
        )

    if age < 1 or age > 120:
        raise HTTPException(
            status_code=400,
            detail="Invalid patient age"
        )

    if not phone.isdigit() or len(phone) != 10:
        raise HTTPException(
            status_code=400,
            detail="Enter a valid 10-digit phone number"
        )

    patients[patient_id] = {
        "name": name.strip(),
        "age": age,
        "gender": gender,
        "phone": phone
    }

    return {
        "message": "Patient added successfully",
        "patient_id": patient_id
    }


# View All Patients

@app.get("/patients")
def get_patients():

    return patients


# View Single Patient

@app.get("/patients/{patient_id}")
def get_patient(patient_id: int):

    if patient_id not in patients:
        raise HTTPException(
            status_code=404,
            detail="Patient not found"
        )

    return patients[patient_id]


# Delete Patient

@app.delete("/patients/{patient_id}")
def delete_patient(patient_id: int):

    if patient_id not in patients:
        raise HTTPException(
            status_code=404,
            detail="Patient not found"
        )

    # Do not delete a patient who has an appointment
    has_appointment = any(
        a["patient_id"] == patient_id
        for a in appointments.values()
    )

    if has_appointment:
        raise HTTPException(
            status_code=400,
            detail="Patient has appointment records"
        )

    del patients[patient_id]

    return {"message": "Patient deleted successfully"}


# ==================================
# DOCTOR MANAGEMENT
# ==================================

# Add Doctor

@app.post("/doctors/{doctor_id}")
def add_doctor(
    doctor_id: int,
    name: str,
    specialization: str,
    experience: int,
    fee: float
):

    if doctor_id in doctors:
        raise HTTPException(
            status_code=400,
            detail="Doctor already exists"
        )

    if not name.strip():
        raise HTTPException(
            status_code=400,
            detail="Doctor name is required"
        )

    if experience < 0:
        raise HTTPException(
            status_code=400,
            detail="Experience cannot be negative"
        )

    if fee < 0:
        raise HTTPException(
            status_code=400,
            detail="Fee cannot be negative"
        )

    doctors[doctor_id] = {
        "name": name.strip(),
        "specialization": specialization,
        "experience": experience,
        "fee": fee
    }

    return {
        "message": "Doctor added successfully",
        "doctor_id": doctor_id
    }


# View All Doctors

@app.get("/doctors")
def get_doctors():

    return doctors


# View Single Doctor

@app.get("/doctors/{doctor_id}")
def get_doctor(doctor_id: int):

    if doctor_id not in doctors:
        raise HTTPException(
            status_code=404,
            detail="Doctor not found"
        )

    return doctors[doctor_id]


# ==================================
# APPOINTMENT MANAGEMENT
# ==================================

# Book Appointment

@app.post("/appointments/{appointment_id}")
def book_appointment(
    appointment_id: int,
    patient_id: int,
    doctor_id: int,
    appointment_date: str,
    appointment_time: str
):

    # Check appointment ID

    if appointment_id in appointments:
        raise HTTPException(
            status_code=400,
            detail="Appointment ID already exists"
        )

    # Check patient

    if patient_id not in patients:
        raise HTTPException(
            status_code=404,
            detail="Patient not found"
        )

    # Check doctor

    if doctor_id not in doctors:
        raise HTTPException(
            status_code=404,
            detail="Doctor not found"
        )

    # Validate date and time

    try:
        selected_date = date.fromisoformat(appointment_date)
        selected_time = datetime.strptime(
            appointment_time, "%H:%M"
        ).time()

    except ValueError:
        raise HTTPException(
            status_code=400,
            detail="Use date YYYY-MM-DD and time HH:MM"
        )

    if selected_date < date.today():
        raise HTTPException(
            status_code=400,
            detail="Appointment date cannot be in the past"
        )

    if selected_date == date.today():
        if selected_time <= datetime.now().time():
            raise HTTPException(
                status_code=400,
                detail="Please select a future appointment time"
            )

    # Check doctor availability

    for appointment in appointments.values():

        if (
            appointment["doctor_id"] == doctor_id
            and appointment["appointment_date"] == appointment_date
            and appointment["appointment_time"] == appointment_time
            and appointment["status"] == "Booked"
        ):

            raise HTTPException(
                status_code=400,
                detail="Doctor is already booked for this time slot"
            )

    # Store appointment

    appointments[appointment_id] = {
        "patient_id": patient_id,
        "doctor_id": doctor_id,
        "appointment_date": appointment_date,
        "appointment_time": appointment_time,
        "status": "Booked"
    }

    return {
        "message": "Appointment booked successfully",
        "appointment_id": appointment_id
    }


# View All Appointments

@app.get("/appointments")
def get_appointments():

    return appointments


# View Single Appointment

@app.get("/appointments/{appointment_id}")
def get_appointment(appointment_id: int):

    if appointment_id not in appointments:
        raise HTTPException(
            status_code=404,
            detail="Appointment not found"
        )

    return appointments[appointment_id]


# Cancel Appointment

@app.delete("/appointments/{appointment_id}")
def cancel_appointment(appointment_id: int):

    if appointment_id not in appointments:
        raise HTTPException(
            status_code=404,
            detail="Appointment not found"
        )

    if appointments[appointment_id]["status"] == "Cancelled":
        raise HTTPException(
            status_code=404,
            detail="Appointment not found"
        )

    if appointments[appointment_id]["status"] =="Cancelled":
       raise HTTPException(
           status_code=400,
           detail="Appintment is already cancelled"
        )

    appointments[appointment_id]["status"]="cancelled"
    


# ==================================
# DASHBOARD SUMMARY
# ==================================

@app.get("/dashboard")
def dashboard():

    total_patients = len(patients)
    total_doctors = len(doctors)
    total_appointments = len(appointments)

    booked = sum(
        1 for a in appointments.values()
        if a["status"] == "Booked"
    )

    cancelled = sum(
        1 for a in appointments.values()
        if a["status"] == "Cancelled"
    )

    return {
        "total_patients": total_patients,
        "total_doctors": total_doctors,
        "total_appointments": total_appointments,
        "booked_appointments": booked,
        "cancelled_appointments": cancelled
    }
