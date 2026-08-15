from fastapi import (
    FastAPI,
    Depends,
    UploadFile,
    File,
    HTTPException
)

import json
import os
import uuid

from sqlalchemy.orm import Session
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from dotenv import load_dotenv
from google import genai
from google.genai import types

load_dotenv()


client = genai.Client(
    api_key=os.getenv("GEMINI_API_KEY")
)
from backend.database import SessionLocal
from backend.models import Patient, Hospital, Visit, MedicalReport

app = FastAPI(title="AI Future Process Designer")

UPLOAD_DIR = "uploads/reports"

os.makedirs(UPLOAD_DIR, exist_ok=True)

app.mount(
    "/uploads",
    StaticFiles(directory="uploads"),
    name="uploads"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Database session
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@app.post("/hospitals")
def create_hospital(
    name: str,
    location: str,
    db: Session = Depends(get_db)
):
    hospital = Hospital(
        name=name,
        location=location
    )

    db.add(hospital)
    db.commit()
    db.refresh(hospital)

    return {
        "message": "Hospital created successfully!",
        "hospital_id": hospital.id,
        "name": hospital.name
    }


@app.post("/patients")
def create_patient(
    name: str,
    phone: str,
    date_of_birth: str,
    gender: str,
    db: Session = Depends(get_db)
):
    patient = Patient(
        name=name,
        phone=phone,
        date_of_birth=date_of_birth,
        gender=gender
    )

    db.add(patient)
    db.commit()
    db.refresh(patient)

    return {
        "message": "Patient created successfully!",
        "patient_id": patient.id,
        "name": patient.name
    }

@app.post("/visits")
def create_visit(
    visit_date: str,
    current_problem: str,
    medical_history: str,
    tests: str,
    reports: str,
    medications: str,
    follow_up: str,
    patient_id: int,
    hospital_id: int,
    doctor_id: int | None = None,

    follow_up_date: str | None = None,
    follow_up_status: str | None = None,

    treatment_outcome: str | None = None,
    outcome_notes: str | None = None,

    db: Session = Depends(get_db)
):
    visit = Visit(
        visit_date=visit_date,
        current_problem=current_problem,
        medical_history=medical_history,
        tests=tests,
        reports=reports,
        medications=medications,
        follow_up=follow_up,

        follow_up_date=follow_up_date,
        follow_up_status=follow_up_status,

        treatment_outcome=treatment_outcome,
        outcome_notes=outcome_notes,

        patient_id=patient_id,
        hospital_id=hospital_id,
        doctor_id=doctor_id
    )

    db.add(visit)
    db.commit()
    db.refresh(visit)

    return {
        "message": "Visit created successfully!",
        "visit_id": visit.id
    }

@app.post("/visits/{visit_id}/reports")
async def upload_medical_report(
    visit_id: int,
    report_name: str,
    description: str | None = None,
    file: UploadFile = File(...),
    db: Session = Depends(get_db)
):
    visit = db.query(Visit).filter(
        Visit.id == visit_id
    ).first()

    if not visit:
        raise HTTPException(
            status_code=404,
            detail="Visit not found"
        )

    if not file.content_type or not file.content_type.startswith("image/"):
        raise HTTPException(
            status_code=400,
            detail="Only image files are allowed"
        )

    extension = os.path.splitext(file.filename)[1]

    unique_filename = f"{uuid.uuid4()}{extension}"

    file_path = os.path.join(
        UPLOAD_DIR,
        unique_filename
    )

    with open(file_path, "wb") as buffer:
        buffer.write(await file.read())

    report = MedicalReport(
        report_name=report_name,
        file_path=f"/uploads/reports/{unique_filename}",
        description=description,
        visit_id=visit_id
    )

    db.add(report)
    db.commit()
    db.refresh(report)

    return {
        "message": "Medical report uploaded successfully!",
        "report_id": report.id,
        "report_name": report.report_name,
        "file_url": report.file_path
    }

@app.get("/patients/{patient_id}/visits")
def get_patient_visits(
    patient_id: int,
    db: Session = Depends(get_db)
):
    visits = db.query(Visit).filter(
        Visit.patient_id == patient_id
    ).all()

    return visits

@app.get("/patients/{patient_id}/summary")
def get_patient_summary(
    patient_id: int,
    db: Session = Depends(get_db)
):
    patient = db.query(Patient).filter(
        Patient.id == patient_id
    ).first()

    if not patient:
        return {"message": "Patient not found"}

    visits = db.query(Visit).filter(
        Visit.patient_id == patient_id
    ).all()

    summary_visits = []

    medical_history = set()
    current_problems = set()
    tests = set()
    medications = set()

    for visit in visits:

        hospital = db.query(Hospital).filter(
            Hospital.id == visit.hospital_id
        ).first()

        summary_visits.append({
            "visit_id": visit.id,
            "hospital_id": visit.hospital_id,
            "hospital_name": hospital.name if hospital else None,
            "visit_date": visit.visit_date,
            "current_problem": visit.current_problem,
            "medical_history": visit.medical_history,
            "tests": visit.tests,
            "reports": visit.reports,
            "medications": visit.medications,
            "follow_up": visit.follow_up
        })

        if visit.medical_history:
            for item in visit.medical_history.split(","):
                medical_history.add(item.strip())

        if visit.current_problem:
            current_problems.add(visit.current_problem.strip())

        if visit.tests:
            for item in visit.tests.split(","):
                tests.add(item.strip())

        if visit.medications:
            for item in visit.medications.split(","):
                medications.add(item.strip())

    return {
        "patient_id": patient.id,
        "patient_name": patient.name,

        "medical_history": sorted(medical_history),
        "current_problems": sorted(current_problems),
        "tests": sorted(tests),
        "medications": sorted(medications),

        "visits": summary_visits
    }

@app.get("/patients/{patient_id}/details")
def get_patient_details(
    patient_id: int,
    db: Session = Depends(get_db)
):
    patient = db.query(Patient).filter(
        Patient.id == patient_id
    ).first()

    if not patient:
        raise HTTPException(
            status_code=404,
            detail="Patient not found"
        )

    visits = db.query(Visit).filter(
        Visit.patient_id == patient_id
    ).order_by(
        Visit.visit_date.desc()
    ).all()

    hospitals = {}

    for visit in visits:

        hospital = db.query(Hospital).filter(
            Hospital.id == visit.hospital_id
        ).first()

        hospital_name = (
            hospital.name
            if hospital
            else "Unknown Hospital"
        )

        if hospital_name not in hospitals:
            hospitals[hospital_name] = {
                "hospital_id": visit.hospital_id,
                "hospital_name": hospital_name,
                "location": hospital.location if hospital else None,
                "visits": []
            }

        reports = []

        for report in visit.medical_reports:
            reports.append({
                "report_id": report.id,
                "report_name": report.report_name,
                "report_date": report.report_date,
                "file_url": report.file_path,
                "description": report.description
            })

        hospitals[hospital_name]["visits"].append({
            "visit_id": visit.id,
            "visit_date": visit.visit_date,

            "current_problem": visit.current_problem,
            "medical_history": visit.medical_history,

            "tests": visit.tests,
            "reports": visit.reports,

            "medications": visit.medications,

            "follow_up": visit.follow_up,
            "follow_up_date": visit.follow_up_date,
            "follow_up_status": visit.follow_up_status,

            "treatment_outcome": visit.treatment_outcome,
            "outcome_notes": visit.outcome_notes,

            "doctor_id": visit.doctor_id,

            "medical_reports": reports
        })

    return {
        "patient_id": patient.id,
        "patient_name": patient.name,
        "phone": patient.phone,
        "date_of_birth": patient.date_of_birth,
        "gender": patient.gender,

        "hospitals": list(hospitals.values())
    }

@app.get("/patients/{patient_id}/ai-summary")
def get_ai_patient_summary(
    patient_id: int,
    db: Session = Depends(get_db)
):
    patient = db.query(Patient).filter(
        Patient.id == patient_id
    ).first()

    if not patient:
        return {"message": "Patient not found"}

    visits = db.query(Visit).filter(
        Visit.patient_id == patient_id
    ).all()

    if not visits:
        return {"message": "No visits found for this patient"}

    patient_data = []

    for visit in visits:

        hospital = db.query(Hospital).filter(
            Hospital.id == visit.hospital_id
        ).first()

        patient_data.append({
            "hospital": hospital.name if hospital else None,
            "visit_date": str(visit.visit_date),
            "current_problem": visit.current_problem,
            "medical_history": visit.medical_history,
            "tests": visit.tests,
            "reports": visit.reports,
            "medications": visit.medications,
            "follow_up": visit.follow_up,
            "follow_up_date": str(visit.follow_up_date)
                if visit.follow_up_date else None,
            "follow_up_status": visit.follow_up_status,
            "treatment_outcome": visit.treatment_outcome,
            "outcome_notes": visit.outcome_notes
        })

    prompt = f"""
You are an AI assistant for a healthcare process management system.

Analyze ONLY the stored patient information provided below.

Patient name:
{patient.name}

Patient records:
{json.dumps(patient_data, indent=2)}

Return ONLY a valid JSON object with exactly these fields:

{{
    "patient_overview": "Short factual overview based only on the records.",
    "medical_history": [],
    "current_problems": [],
    "tests_and_reports": [],
    "medications": [],
    "follow_up": [],
    "recommended_process": []
}}

Rules:

1. Use ONLY the information provided.
2. Do NOT invent medical information.
3. Do NOT diagnose the patient.
4. Do NOT recommend new medicines or treatments.
5. recommended_process should contain healthcare workflow steps such as:
   reviewing history, reviewing reports, doctor review,
   checking follow-up status, reviewing treatment outcome,
   and updating documentation.
6. Keep array items short and clear.
7. Return JSON only.
"""

    try:

        response = client.models.generate_content(
            model="gemini-3.6-flash",
            contents=prompt,
            config=types.GenerateContentConfig(
                response_mime_type="application/json"
            )
        )

        ai_result = json.loads(response.text)

        return {
            "patient_id": patient.id,
            "patient_name": patient.name,
            "ai_summary": ai_result
        }

    except Exception as e:

        print("Gemini AI Error:", str(e))

        return {
            "patient_id": patient.id,
            "patient_name": patient.name,
            "ai_summary": {
                "patient_overview":
                    "AI summary could not be generated.",
                "medical_history": [],
                "current_problems": [],
                "tests_and_reports": [],
                "medications": [],
                "follow_up": [],
                "recommended_process": [
                    "Review patient's medical history.",
                    "Review available test reports.",
                    "Review previous hospital visits.",
                    "Check follow-up information.",
                    "Update patient documentation."
                ]
            },
            "ai_error": str(e)
        }

    # Serve frontend
app.mount(
    "/",
    StaticFiles(directory="frontend", html=True),
    name="frontend"
)