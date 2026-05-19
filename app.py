import os
import shutil
import uuid
from typing import List

from fastapi import Depends, FastAPI, File, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session

from database import SessionLocal, engine
from matcher import calculate_match
from models import Base, JobDescription, Resume
from resume_parser import extract_text
from schemas import JobDescriptionOut, MatchResult, ResumeOut, UploadResponse
from skill_extractor import extract_skills

# Create SQLite tables on startup
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Resume Matcher API",
    description="Upload resumes & job descriptions, extract skills, and compute match scores.",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

UPLOAD_FOLDER = "uploads"
ALLOWED_EXTENSIONS = {".pdf", ".docx", ".txt"}

os.makedirs(UPLOAD_FOLDER, exist_ok=True)


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def validate_file(file: UploadFile) -> None:
    if not file.filename:
        raise HTTPException(status_code=400, detail="No filename provided")
    ext = os.path.splitext(file.filename)[1].lower()
    if ext not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=400,
            detail="Unsupported format. Upload PDF, DOCX, or TXT only.",
        )


def save_upload(file: UploadFile) -> str:
    """Save file with unique name to avoid collisions."""
    unique_name = f"{uuid.uuid4().hex}_{file.filename}"
    file_path = os.path.join(UPLOAD_FOLDER, unique_name)
    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)
    return file_path


def skills_to_list(skills_str: str) -> List[str]:
    if not skills_str:
        return []
    return [s.strip() for s in skills_str.split(",") if s.strip()]


@app.get("/")
def home():
    return {"message": "Resume Matcher API Running", "docs": "/docs"}


@app.post("/upload-resume", response_model=UploadResponse)
async def upload_resume(file: UploadFile = File(...), db: Session = Depends(get_db)):
    """
    1. Accept resume file (PDF/DOCX/TXT)
    2. Extract text → extract skills → save to `resumes` table
    """
    validate_file(file)
    file_path = save_upload(file)

    try:
        extracted_text = extract_text(file_path)
    except ValueError as e:
        os.remove(file_path)
        raise HTTPException(status_code=400, detail=str(e))

    skills = extract_skills(extracted_text)

    resume = Resume(
        filename=file.filename,
        file_path=file_path,
        extracted_text=extracted_text,
        skills=", ".join(skills),
    )
    db.add(resume)
    db.commit()
    db.refresh(resume)

    return UploadResponse(id=resume.id, filename=resume.filename, skills=skills)


@app.post("/upload-jd", response_model=UploadResponse)
async def upload_jd(file: UploadFile = File(...), db: Session = Depends(get_db)):
    """
    1. Accept job description file (PDF/DOCX/TXT)
    2. Extract text → extract skills → save to `job_descriptions` table
    """
    validate_file(file)
    file_path = save_upload(file)

    try:
        extracted_text = extract_text(file_path)
    except ValueError as e:
        os.remove(file_path)
        raise HTTPException(status_code=400, detail=str(e))

    skills = extract_skills(extracted_text)

    jd = JobDescription(
        filename=file.filename,
        file_path=file_path,
        extracted_text=extracted_text,
        skills=", ".join(skills),
    )
    db.add(jd)
    db.commit()
    db.refresh(jd)

    return UploadResponse(id=jd.id, filename=jd.filename, skills=skills)


@app.get("/resumes", response_model=List[ResumeOut])
def list_resumes(db: Session = Depends(get_db)):
    """List all stored resumes."""
    rows = db.query(Resume).order_by(Resume.created_at.desc()).all()
    return [
        ResumeOut(
            id=r.id,
            filename=r.filename,
            skills=skills_to_list(r.skills),
            created_at=r.created_at,
        )
        for r in rows
    ]


@app.get("/job-descriptions", response_model=List[JobDescriptionOut])
def list_job_descriptions(db: Session = Depends(get_db)):
    """List all stored job descriptions."""
    rows = db.query(JobDescription).order_by(JobDescription.created_at.desc()).all()
    return [
        JobDescriptionOut(
            id=j.id,
            filename=j.filename,
            skills=skills_to_list(j.skills),
            created_at=j.created_at,
        )
        for j in rows
    ]


@app.get("/match/{resume_id}/{jd_id}", response_model=MatchResult)
def match_resume_jd(resume_id: int, jd_id: int, db: Session = Depends(get_db)):
    """
    Load resume + JD from DB, compare skill sets, return match score.
    """
    resume = db.query(Resume).filter(Resume.id == resume_id).first()
    jd = db.query(JobDescription).filter(JobDescription.id == jd_id).first()

    if not resume:
        raise HTTPException(status_code=404, detail="Resume not found")
    if not jd:
        raise HTTPException(status_code=404, detail="Job description not found")

    resume_skills = skills_to_list(resume.skills)
    jd_skills = skills_to_list(jd.skills)

    result = calculate_match(resume_skills, jd_skills)
    return MatchResult(**result)
