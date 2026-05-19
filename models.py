from datetime import datetime

from sqlalchemy import Column, DateTime, Integer, String, Text

from database import Base


class Resume(Base):
    """Stores uploaded resume files and extracted data."""

    __tablename__ = "resumes"

    id = Column(Integer, primary_key=True, index=True)
    filename = Column(String(255), nullable=False)
    file_path = Column(String(512), nullable=False)
    extracted_text = Column(Text)
    skills = Column(Text)  # comma-separated skill list
    created_at = Column(DateTime, default=datetime.utcnow)


class JobDescription(Base):
    """Stores uploaded job description files and extracted data."""

    __tablename__ = "job_descriptions"

    id = Column(Integer, primary_key=True, index=True)
    filename = Column(String(255), nullable=False)
    file_path = Column(String(512), nullable=False)
    extracted_text = Column(Text)
    skills = Column(Text)  # comma-separated skill list
    created_at = Column(DateTime, default=datetime.utcnow)
