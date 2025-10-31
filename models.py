"""
Database models for Job Application Automation System
"""
from sqlalchemy import Column, String, Integer, Float, DateTime, Boolean, Text, Enum, ForeignKey, create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship
from datetime import datetime
import enum
import json

Base = declarative_base()


class ApplicationStatus(str, enum.Enum):
    """Status of submitted applications"""
    PENDING = "pending"
    AWAITING_APPROVAL = "awaiting_approval"
    SENT = "sent"
    REJECTED = "rejected"
    FAILED = "failed"
    ARCHIVED = "archived"


class MatchConfidence(str, enum.Enum):
    """Confidence levels for job matches"""
    HIGH = "high"  # 80%+
    MEDIUM = "medium"  # 70-79%
    LOW = "low"  # <70%


class Resume(Base):
    """Store parsed resume data"""
    __tablename__ = "resumes"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(String(255), unique=True, index=True)
    original_filename = Column(String(255))
    file_path = Column(String(512))
    
    # Extracted data
    full_name = Column(String(255))
    email = Column(String(255))
    phone = Column(String(20))
    
    # Skills storage (JSON)
    technical_skills = Column(Text)  # JSON array
    soft_skills = Column(Text)  # JSON array
    
    # Experience
    total_years_experience = Column(Integer)
    companies = Column(Text)  # JSON array
    job_titles = Column(Text)  # JSON array
    key_responsibilities = Column(Text)  # JSON
    
    # Education
    education = Column(Text)  # JSON array
    certifications = Column(Text)  # JSON array
    
    # Metadata
    uploaded_at = Column(DateTime, default=datetime.utcnow)
    last_updated = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    parsed_successfully = Column(Boolean, default=False)
    parsing_errors = Column(Text)  # JSON array
    
    # Vector storage reference (for semantic search)
    vector_id = Column(String(255))
    
    # Relationships
    applications = relationship("JobApplication", back_populates="resume")
    
    def to_dict(self):
        return {
            "id": self.id,
            "user_id": self.user_id,
            "full_name": self.full_name,
            "email": self.email,
            "phone": self.phone,
            "technical_skills": json.loads(self.technical_skills) if self.technical_skills else [],
            "soft_skills": json.loads(self.soft_skills) if self.soft_skills else [],
            "total_years_experience": self.total_years_experience,
            "companies": json.loads(self.companies) if self.companies else [],
            "job_titles": json.loads(self.job_titles) if self.job_titles else [],
        }


class JobOpportunity(Base):
    """Store detected job opportunities from emails"""
    __tablename__ = "job_opportunities"
    
    id = Column(Integer, primary_key=True, index=True)
    
    # Email source
    email_message_id = Column(String(512), unique=True, index=True)
    from_email = Column(String(255))
    received_date = Column(DateTime)
    raw_email_body = Column(Text)
    
    # Extracted job details
    job_title = Column(String(255), index=True)
    company_name = Column(String(255), index=True)
    job_description = Column(Text)
    required_qualifications = Column(Text)  # JSON array
    required_skills = Column(Text)  # JSON array
    responsibilities = Column(Text)  # JSON array
    
    # Job metadata
    experience_level_required = Column(String(100))
    employment_type = Column(String(50))  # Full-time, Part-time, Contract, etc.
    location = Column(String(255))
    salary_range = Column(String(100))
    remote_available = Column(Boolean)
    relocation_required = Column(Boolean, default=False)
    application_deadline = Column(DateTime)
    job_url = Column(String(512))
    
    # Application contact
    apply_email = Column(String(255), index=True)
    apply_name = Column(String(255))
    
    # Processing metadata
    detected_at = Column(DateTime, default=datetime.utcnow)
    processed = Column(Boolean, default=False)
    parsing_confidence = Column(Float)  # 0.0-1.0
    
    # Relationships
    applications = relationship("JobApplication", back_populates="opportunity")


class JobApplication(Base):
    """Track all submitted applications"""
    __tablename__ = "job_applications"
    
    id = Column(Integer, primary_key=True, index=True)
    resume_id = Column(Integer, ForeignKey("resumes.id"), index=True)
    opportunity_id = Column(Integer, ForeignKey("job_opportunities.id"), index=True)
    
    # Matching details
    confidence_score = Column(Float)  # 0.0-1.0
    confidence_level = Column(String(20))  # HIGH, MEDIUM, LOW
    skill_match_percentage = Column(Float)
    experience_match_percentage = Column(Float)
    role_alignment_percentage = Column(Float)
    match_explanation = Column(Text)
    
    # Application details
    status = Column(String(50), default=ApplicationStatus.PENDING.value, index=True)
    application_message = Column(Text)  # Cover letter or message sent
    sent_at = Column(DateTime)
    sent_from_email = Column(String(255))
    response_status = Column(String(100))  # "bounce", "delivered", "open", etc.
    
    # User actions
    user_approved = Column(Boolean, default=False)
    user_approved_at = Column(DateTime)
    approved_by = Column(String(255))
    user_notes = Column(Text)
    
    # Metadata
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    error_message = Column(Text)
    retry_count = Column(Integer, default=0)
    
    # Relationships
    resume = relationship("Resume", back_populates="applications")
    opportunity = relationship("JobOpportunity", back_populates="applications")


class EmailLog(Base):
    """Log all email activities for debugging and compliance"""
    __tablename__ = "email_logs"
    
    id = Column(Integer, primary_key=True, index=True)
    application_id = Column(Integer, ForeignKey("job_applications.id"))
    
    # Email details
    recipient = Column(String(255))
    subject = Column(String(512))
    status = Column(String(50))  # "sent", "bounced", "failed", etc.
    
    # Tracking
    message_id = Column(String(512), unique=True)
    sent_at = Column(DateTime, default=datetime.utcnow)
    response_received_at = Column(DateTime)
    
    # Content (encrypted in production)
    body_preview = Column(Text)
    attachments = Column(Text)  # JSON array of attachment info
    
    # Errors
    error_details = Column(Text)
    smtp_response = Column(Text)


class UserPreference(Base):
    """Store user-specific preferences and filters"""
    __tablename__ = "user_preferences"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(String(255), unique=True, index=True)
    
    # Filters
    company_whitelist = Column(Text)  # JSON array
    company_blacklist = Column(Text)  # JSON array
    job_title_include = Column(Text)  # JSON array
    job_title_exclude = Column(Text)  # JSON array
    excluded_locations = Column(Text)  # JSON array
    
    # Preferences
    min_confidence_threshold = Column(Float, default=0.70)
    require_manual_approval = Column(Boolean, default=False)
    max_applications_per_day = Column(Integer, default=5)
    batch_send_enabled = Column(Boolean, default=False)
    
    # Communication
    send_daily_digest = Column(Boolean, default=True)
    digest_time = Column(String(5))  # "09:00" format
    
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


class ApplicationLog(Base):
    """Comprehensive audit log for all system actions"""
    __tablename__ = "application_logs"
    
    id = Column(Integer, primary_key=True, index=True)
    application_id = Column(Integer, ForeignKey("job_applications.id"))
    
    # Action details
    action = Column(String(100))  # "created", "approved", "sent", "failed", etc.
    action_by = Column(String(255))  # User or system
    timestamp = Column(DateTime, default=datetime.utcnow)
    
    # Details
    details = Column(Text)  # JSON object with action-specific details
    error_message = Column(Text)
    
    # Metadata
    user_id = Column(String(255), index=True)
    session_id = Column(String(255))
