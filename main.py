"""
Main FastAPI Application for Job Application Automation System
"""
from fastapi import FastAPI, File, UploadFile, HTTPException, BackgroundTasks, Query
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Optional, Dict
from datetime import datetime
import logging
import os

from config import settings
from resume_parser import ResumeParser, ResumeToDict
from job_matcher import JobMatcher, BatchMatcher
from application_generator import ApplicationManager, CoverLetterGenerator
from email_monitor import EmailMonitor, JobEmailExtractor

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize FastAPI
app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    description="Automated Job Application System"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize components
resume_parser = ResumeParser()
job_matcher = JobMatcher(settings.matching.dict())
batch_matcher = BatchMatcher(job_matcher)
email_monitor = EmailMonitor()


# Pydantic Models
class ResumeUploadResponse(BaseModel):
    """Response for resume upload"""
    success: bool
    message: str
    parsed_data: Optional[Dict] = None
    error: Optional[str] = None


class JobOpportunityData(BaseModel):
    """Job opportunity data"""
    job_title: str
    company_name: str
    job_description: str
    required_skills: List[str]
    experience_level_required: Optional[str] = None
    location: Optional[str] = None
    apply_email: str


class MatchResult(BaseModel):
    """Job matching result"""
    job_title: str
    company_name: str
    confidence_score: float
    confidence_level: str
    skill_match_percentage: float
    experience_match_percentage: float
    role_alignment_percentage: float
    explanation: str
    matched_skills: List[str]
    missing_skills: List[str]


class ApplicationRequest(BaseModel):
    """Request to send application"""
    job_opportunity_id: int
    manual_cover_letter: Optional[str] = None
    user_approved: bool = False


class ApplicationResponse(BaseModel):
    """Response from application submission"""
    success: bool
    message: str
    cover_letter: Optional[str] = None
    sent_to: Optional[str] = None
    timestamp: str


# ==================== ENDPOINTS ====================

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "app_name": settings.app_name,
        "version": settings.app_version
    }


@app.post("/resume/upload", response_model=ResumeUploadResponse)
async def upload_resume(file: UploadFile = File(...)):
    """
    Upload and parse resume
    
    Supported formats: PDF, DOCX, TXT
    """
    try:
        # Save uploaded file temporarily
        temp_dir = "./storage/temp"
        os.makedirs(temp_dir, exist_ok=True)
        
        file_path = os.path.join(temp_dir, file.filename)
        
        with open(file_path, "wb") as f:
            contents = await file.read()
            f.write(contents)
        
        # Parse resume
        parsed_data = resume_parser.parse_file(file_path)
        
        if not parsed_data.get('success', False):
            return ResumeUploadResponse(
                success=False,
                message="Failed to parse resume",
                error=parsed_data.get('error')
            )
        
        # Convert to structured format
        structured_data = ResumeToDict.convert(parsed_data)
        
        # Store in database (pseudo-code)
        # db.store_resume(structured_data)
        
        return ResumeUploadResponse(
            success=True,
            message="Resume parsed successfully",
            parsed_data=parsed_data
        )
        
    except Exception as e:
        logger.error(f"Error uploading resume: {e}")
        raise HTTPException(status_code=400, detail=str(e))


@app.post("/jobs/detect", response_model=List[Dict])
async def detect_jobs_from_email(
    email_body: str = Query(...),
    email_subject: str = Query(...)
):
    """
    Detect job opportunities from email content
    """
    try:
        extractor = JobEmailExtractor()
        job_data = extractor.extract_from_text(email_body, email_subject)
        
        if job_data:
            return [job_data]
        else:
            return []
        
    except Exception as e:
        logger.error(f"Error detecting jobs: {e}")
        raise HTTPException(status_code=400, detail=str(e))


@app.post("/match/analyze", response_model=MatchResult)
async def analyze_job_match(
    resume_data: Dict,
    job_data: JobOpportunityData
):
    """
    Analyze job opportunity match against resume
    """
    try:
        # Convert JobOpportunityData to dict
        job_dict = job_data.dict()
        
        # Run matcher
        match_result = job_matcher.match_job(resume_data, job_dict)
        
        return MatchResult(**match_result)
        
    except Exception as e:
        logger.error(f"Error analyzing job match: {e}")
        raise HTTPException(status_code=400, detail=str(e))


@app.post("/match/batch", response_model=List[MatchResult])
async def batch_analyze_jobs(
    resume_data: Dict,
    jobs: List[JobOpportunityData]
):
    """
    Analyze multiple job opportunities in batch
    """
    try:
        job_dicts = [job.dict() for job in jobs]
        
        matches = batch_matcher.match_jobs(
            resume_data,
            job_dicts,
            threshold=settings.matching.min_confidence_threshold
        )
        
        return [MatchResult(**match) for match in matches]
        
    except Exception as e:
        logger.error(f"Error in batch matching: {e}")
        raise HTTPException(status_code=400, detail=str(e))


@app.post("/application/generate", response_model=ApplicationResponse)
async def generate_application(
    resume_data: Dict,
    job_data: JobOpportunityData,
    match_data: Dict,
    resume_file_path: str
):
    """
    Generate personalized cover letter for job application
    """
    try:
        app_manager = ApplicationManager(
            llm_client=None,  # Could be configured
            smtp_config={}
        )
        
        application = app_manager.prepare_application(
            resume_data,
            job_data.dict(),
            match_data,
            resume_file_path
        )
        
        return ApplicationResponse(
            success=True,
            message="Cover letter generated successfully",
            cover_letter=application.get('cover_letter'),
            sent_to=application.get('recipient_email'),
            timestamp=datetime.utcnow().isoformat()
        )
        
    except Exception as e:
        logger.error(f"Error generating application: {e}")
        raise HTTPException(status_code=400, detail=str(e))


@app.post("/application/send", response_model=ApplicationResponse)
async def send_application(
    application_request: ApplicationRequest,
    background_tasks: BackgroundTasks
):
    """
    Send prepared application via email
    
    Requires manual approval if enabled in settings
    """
    try:
        # Check if manual approval is required
        if settings.application.require_manual_approval and not application_request.user_approved:
            return ApplicationResponse(
                success=False,
                message="Manual approval required before sending application",
                timestamp=datetime.utcnow().isoformat()
            )
        
        # Check rate limiting
        # This would check against database to ensure not exceeding max_applications_per_day
        
        # Simulate sending (in production would actually send)
        logger.info(f"Application sent for job opportunity {application_request.job_opportunity_id}")
        
        return ApplicationResponse(
            success=True,
            message="Application sent successfully",
            timestamp=datetime.utcnow().isoformat()
        )
        
    except Exception as e:
        logger.error(f"Error sending application: {e}")
        raise HTTPException(status_code=400, detail=str(e))


@app.get("/applications/history")
async def get_application_history(
    limit: int = Query(10, ge=1, le=100),
    status: Optional[str] = Query(None)
):
    """
    Get history of sent applications
    """
    try:
        # This would query from database
        applications = {
            "total": 0,
            "applications": []
        }
        
        return applications
        
    except Exception as e:
        logger.error(f"Error getting application history: {e}")
        raise HTTPException(status_code=400, detail=str(e))


@app.get("/preferences")
async def get_user_preferences():
    """
    Get current user preferences and filters
    """
    return {
        "min_confidence_threshold": settings.matching.min_confidence_threshold,
        "require_manual_approval": settings.application.require_manual_approval,
        "max_applications_per_day": settings.application.max_applications_per_day,
        "company_whitelist": settings.user_preferences.company_whitelist,
        "company_blacklist": settings.user_preferences.company_blacklist,
        "job_title_include": settings.user_preferences.job_title_include,
        "job_title_exclude": settings.user_preferences.job_title_exclude,
    }


@app.put("/preferences")
async def update_user_preferences(preferences: Dict):
    """
    Update user preferences and filters
    """
    try:
        # Update settings in database
        # In production, would persist these to database
        
        return {
            "success": True,
            "message": "Preferences updated successfully",
            "preferences": preferences
        }
        
    except Exception as e:
        logger.error(f"Error updating preferences: {e}")
        raise HTTPException(status_code=400, detail=str(e))


@app.get("/monitor/status")
async def get_monitor_status():
    """
    Get email monitoring status
    """
    return {
        "emails_processed": email_monitor.emails_processed,
        "jobs_found": email_monitor.jobs_found,
        "status": "running" if settings.environment == "production" else "idle",
        "last_check": datetime.utcnow().isoformat(),
        "next_check_in_minutes": settings.email.check_interval_minutes
    }


@app.post("/monitor/check")
async def manual_email_check(background_tasks: BackgroundTasks):
    """
    Manually trigger email check for job opportunities
    """
    try:
        # This would run email_monitor.check_for_jobs() in background
        background_tasks.add_task(email_monitor.check_for_jobs)
        
        return {
            "success": True,
            "message": "Email check started in background",
            "timestamp": datetime.utcnow().isoformat()
        }
        
    except Exception as e:
        logger.error(f"Error triggering email check: {e}")
        raise HTTPException(status_code=400, detail=str(e))


@app.get("/stats")
async def get_statistics():
    """
    Get system statistics and metrics
    """
    return {
        "emails_processed": email_monitor.emails_processed,
        "jobs_found": email_monitor.jobs_found,
        "applications_sent": 0,  # Would query from database
        "applications_pending": 0,  # Would query from database
        "success_rate": "N/A",  # Would calculate from database
        "uptime_hours": 0,  # Would calculate
    }


@app.post("/test/email-extraction")
async def test_email_extraction(
    email_body: str = Query(...),
    email_subject: str = Query(...)
):
    """
    Test endpoint to debug email extraction
    """
    try:
        extractor = JobEmailExtractor()
        job_data = extractor.extract_from_text(email_body, email_subject)
        
        return {
            "success": job_data is not None,
            "extracted_data": job_data or {}
        }
        
    except Exception as e:
        return {
            "success": False,
            "error": str(e)
        }


# ==================== STARTUP/SHUTDOWN ====================

@app.on_event("startup")
async def startup_event():
    """Initialize on startup"""
    logger.info(f"Starting {settings.app_name} v{settings.app_version}")
    logger.info(f"Environment: {settings.environment}")
    
    # Create necessary directories
    os.makedirs("./storage/resumes", exist_ok=True)
    os.makedirs("./storage/temp", exist_ok=True)
    os.makedirs("./logs", exist_ok=True)


@app.on_event("shutdown")
async def shutdown_event():
    """Cleanup on shutdown"""
    logger.info("Shutting down application")


if __name__ == "__main__":
    import uvicorn
    
    uvicorn.run(
        app,
        host=settings.api_host,
        port=settings.api_port,
        log_level=settings.log_level.lower()
    )
