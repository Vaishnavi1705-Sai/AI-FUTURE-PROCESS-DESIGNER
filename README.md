# AI Future Process Designer

AI-powered patient process and medical record management system.

## Project Overview

AI Future Process Designer is a healthcare process management application
designed to organize and present a patient's medical history, hospital visits,
medical reports, medications, follow-ups, and treatment information in one place.

The system allows users to enter a Patient ID and retrieve the patient's
recorded medical information. It also uses Google Gemini AI to analyze the
stored patient records and generate a structured patient summary and
AI-recommended healthcare workflow.

## Features

- Patient search using Patient ID
- Patient medical history
- Current health problems recorded during visits
- Hospital-wise visit history
- Doctor and hospital information
- Tests and medical reports
- Medical report image uploads
- Medical report storage linked to patient visits
- Prescribed medications
- Follow-up dates and status
- Treatment outcome tracking
- AI-powered patient summary using Google Gemini
- AI-generated overview of medical history, current problems, tests, medications, and follow-ups
- AI-recommended healthcare workflow based on stored patient records
- PostgreSQL database for persistent patient records

## Technology Stack

### Frontend
- HTML
- CSS
- JavaScript

### Backend
- Python
- FastAPI
- SQLAlchemy

### Database
- PostgreSQL

### AI
- Google Gemini API
- Gemini Flash model for patient record summarization
- Structured JSON-based AI responses
- AI-generated healthcare workflow recommendations

### Database Migration
- Alembic

## Project Structure

```text
AI Future Process Designer/
│
├── backend/
│   ├── database.py
│   ├── main.py
│   ├── models.py
│   └── test_gemini.py
│
├── frontend/
│   ├── index.html
│   ├── script.js
│   └── style.css
│
├── alembic/
│   ├── versions/
│   ├── env.py
│   └── script.py.mako
│
├── uploads/
├── alembic.ini
├── README.md
└── requirements.txt

## Architecture Diagram

https://drive.google.com/file/d/1WhxZXgics84cGqmjTQfILLBJWPauEnev/view?usp=sharing

## ER Diagram

https://drive.google.com/file/d/14bB-3G3AcOKjl7-xLVJX7phtH7W2aR95/view?usp=sharing



