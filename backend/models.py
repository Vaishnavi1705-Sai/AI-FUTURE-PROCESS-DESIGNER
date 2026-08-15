from sqlalchemy import Column, Integer, String, Text, Date, ForeignKey
from sqlalchemy.orm import relationship

from backend.database import Base


class Patient(Base):
    __tablename__ = "patients"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False)
    phone = Column(String(20), unique=True, nullable=False)
    date_of_birth = Column(Date, nullable=True)
    gender = Column(String(20), nullable=True)

    visits = relationship("Visit", back_populates="patient")


class Hospital(Base):
    __tablename__ = "hospitals"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(200), nullable=False)
    location = Column(String(300), nullable=True)

    doctors = relationship("Doctor", back_populates="hospital")
    visits = relationship("Visit", back_populates="hospital")


class Doctor(Base):
    __tablename__ = "doctors"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False)
    specialization = Column(String(150), nullable=True)

    hospital_id = Column(Integer, ForeignKey("hospitals.id"))

    hospital = relationship("Hospital", back_populates="doctors")
    visits = relationship("Visit", back_populates="doctor")


class Visit(Base):
    __tablename__ = "visits"

    id = Column(Integer, primary_key=True, index=True)

    visit_date = Column(Date, nullable=False)

    current_problem = Column(Text, nullable=True)
    medical_history = Column(Text, nullable=True)
    tests = Column(Text, nullable=True)
    reports = Column(Text, nullable=True)
    medications = Column(Text, nullable=True)
    follow_up = Column(Text, nullable=True)

    # NEW: Follow-up information
    follow_up_date = Column(Date, nullable=True)
    follow_up_status = Column(String(30), nullable=True)

    # NEW: Treatment outcome
    treatment_outcome = Column(String(50), nullable=True)
    outcome_notes = Column(Text, nullable=True)

    patient_id = Column(
        Integer,
        ForeignKey("patients.id"),
        nullable=False
    )

    hospital_id = Column(
        Integer,
        ForeignKey("hospitals.id"),
        nullable=False
    )

    doctor_id = Column(
        Integer,
        ForeignKey("doctors.id"),
        nullable=True
    )

    patient = relationship("Patient", back_populates="visits")
    hospital = relationship("Hospital", back_populates="visits")
    doctor = relationship("Doctor", back_populates="visits")

    # NEW: Medical reports
    medical_reports = relationship(
        "MedicalReport",
        back_populates="visit",
        cascade="all, delete-orphan"
    )


class MedicalReport(Base):
    __tablename__ = "medical_reports"

    id = Column(Integer, primary_key=True, index=True)

    report_name = Column(String(200), nullable=False)
    report_date = Column(Date, nullable=True)

    # Path of uploaded report image/file
    file_path = Column(String(500), nullable=True)

    # Short description of the report
    description = Column(Text, nullable=True)

    visit_id = Column(
        Integer,
        ForeignKey("visits.id"),
        nullable=False
    )

    visit = relationship(
        "Visit",
        back_populates="medical_reports"
    )