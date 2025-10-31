# Job Application Automation System

An intelligent, automated system that monitors incoming emails for job opportunities, evaluates them against your resume, and sends personalized applications with cover letters.

## Features

✅ **Email Monitoring** - Continuously monitors Gmail or IMAP inbox for job opportunities  
✅ **Smart Resume Parsing** - Extracts skills, experience, education from PDF/DOCX/TXT  
✅ **Job Matching Algorithm** - Semantic and keyword-based matching with confidence scoring  
✅ **Personalized Applications** - LLM-powered cover letter generation  
✅ **Safety Controls** - Manual approval, rate limiting, company filters  
✅ **Comprehensive Logging** - Full audit trail of all applications sent  
✅ **REST API** - Complete API for integration with other tools  
✅ **User Preferences** - Customizable filters and matching thresholds  

## Architecture

```
┌─────────────────────────────────────────────────────┐
│          Email Monitoring Service                    │
│  (Gmail API / IMAP - Continuous Background Polling)  │
└──────────────────┬──────────────────────────────────┘
                   │
                   ▼
┌─────────────────────────────────────────────────────┐
│        Job Email Extraction & Parsing                │
│     (Extract job details, skills, requirements)      │
└──────────────────┬──────────────────────────────────┘
                   │
                   ▼
┌─────────────────────────────────────────────────────┐
│    Resume Parser & Storage                           │
│  (Parse user resume, store in database)              │
└──────────────────┬──────────────────────────────────┘
                   │
                   ▼
┌─────────────────────────────────────────────────────┐
│      Job Matching Algorithm                          │
│  (Skill Match | Experience Match | Role Alignment)   │
└──────────────────┬──────────────────────────────────┘
                   │
                   ▼
            ┌──────┴──────┐
            │             │
       ┌────▼────┐   ┌────▼────┐
       │ Matches │   │ No Match │
       └────┬────┘   └──────────┘
            │
            ▼
┌─────────────────────────────────────────────────────┐
│   Application Generation Pipeline                    │
│  ┌─ Cover Letter Generation (LLM/Template)         │
│  ├─ Email Template Creation                        │
│  └─ Resume Attachment Preparation                  │
└──────────────────┬──────────────────────────────────┘
                   │
                   ▼
            ┌──────┴──────┐
            │             │
    ┌───────▼────┐   ┌────▼─────────┐
    │ Auto-Send  │   │Manual Approval│
    └───────┬────┘   └────┬─────────┘
            │             │
            └──────┬──────┘
                   ▼
┌─────────────────────────────────────────────────────┐
│       Email Sending Service                          │
│     (SMTP - Rate Limited, With Logging)              │
└──────────────────┬──────────────────────────────────┘
                   │
                   ▼
┌─────────────────────────────────────────────────────┐
│     Database & Audit Logging                         │
│  (PostgreSQL - Applications, Logs, Preferences)      │
└─────────────────────────────────────────────────────┘
```

## System Requirements

- Python 3.9+
- PostgreSQL 13+ (or MongoDB alternative)
- SMTP server access or Gmail API credentials
- 2GB RAM minimum
- Linux/macOS/Windows

## Installation

### 1. Clone Repository and Setup

```bash
git clone <repository-url>
cd job-application-system
```

### 2. Create Virtual Environment

```bash
python -m venv venv

# On Linux/macOS
source venv/bin/activate

# On Windows
venv\Scripts\activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt

# Download spaCy model for NLP
python -m spacy download en_core_web_sm
```

### 4. Configure Environment

Create a `.env` file in the root directory:

```env
# Database Configuration
DB_DATABASE_URL=postgresql://user:password@localhost:5432/job_applications

# Email Configuration (Gmail)
EMAIL_GMAIL_ENABLED=true
EMAIL_GMAIL_CREDENTIALS_FILE=credentials.json
EMAIL_CHECK_INTERVAL_MINUTES=30

# Resume Configuration
RESUME_SUPPORTED_FORMATS=pdf,docx,doc,txt
RESUME_STORAGE_PATH=./storage/resumes

# Matching Configuration
MATCHING_MIN_CONFIDENCE_THRESHOLD=0.70
MATCHING_SKILL_MATCH_WEIGHT=0.40
MATCHING_EXPERIENCE_MATCH_WEIGHT=0.30
MATCHING_ROLE_ALIGNMENT_WEIGHT=0.30

# Application Configuration
APP_REQUIRE_MANUAL_APPROVAL=false
APP_MAX_APPLICATIONS_PER_DAY=5
APP_USE_LLM_COVER_LETTER=true

# LLM Configuration (Anthropic)
LLM_PROVIDER=anthropic
LLM_ANTHROPIC_API_KEY=your-api-key-here
LLM_MODEL=claude-3-sonnet-20240229

# API Configuration
API_HOST=0.0.0.0
API_PORT=8000
DEBUG=false
ENVIRONMENT=development
```

### 5. Setup Database

```bash
# Create PostgreSQL database
createdb job_applications

# Run migrations (if using SQLAlchemy)
python -c "from models import Base; Base.metadata.create_all()"
```

### 6. Setup Gmail API (Optional)

If using Gmail API instead of IMAP:

```bash
# 1. Go to Google Cloud Console
# 2. Create a new project
# 3. Enable Gmail API
# 4. Create OAuth 2.0 credentials (Desktop app)
# 5. Download credentials.json and place in project root
# 6. Run the application - it will prompt you to authorize
```

## Running the Application

### Start the Server

```bash
# Development mode with hot reload
python -m uvicorn main:app --reload --host 0.0.0.0 --port 8000

# Production mode
uvicorn main:app --host 0.0.0.0 --port 8000 --workers 4
```

### Access API Documentation

- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

## API Endpoints

### Resume Management

```bash
# Upload and parse resume
POST /resume/upload
Content-Type: multipart/form-data
Body: file=<resume.pdf>
```

Response:
```json
{
  "success": true,
  "message": "Resume parsed successfully",
  "parsed_data": {
    "full_name": "Tarun",
    "email": "tarun@example.com",
    "total_years_experience": 8,
    "technical_skills": ["C#", ".NET", "Azure", "SQL Server"],
    "job_titles": ["Senior Software Engineer", "Full Stack Developer"]
  }
}
```

### Job Detection

```bash
# Detect job opportunity from email
POST /jobs/detect?email_body=...&email_subject=...
```

Response:
```json
[
  {
    "job_title": "Senior .NET Developer",
    "company_name": "Wells Fargo",
    "required_skills": ["C#", ".NET 8", "Azure", "SQL"],
    "experience_level_required": "senior",
    "apply_email": "careers@wellsfargo.com"
  }
]
```

### Job Matching

```bash
# Analyze single job match
POST /match/analyze
Content-Type: application/json
Body: {
  "resume_data": {...},
  "job_data": {
    "job_title": "Senior .NET Developer",
    "company_name": "Wells Fargo",
    "required_skills": ["C#", ".NET 8"],
    ...
  }
}
```

Response:
```json
{
  "confidence_score": 0.85,
  "confidence_level": "HIGH",
  "skill_match_percentage": 90.0,
  "experience_match_percentage": 85.0,
  "role_alignment_percentage": 80.0,
  "explanation": "Excellent skill match with strong overlap...",
  "matched_skills": ["C#", ".NET", "Azure"],
  "missing_skills": ["Go"]
}
```

### Application Generation & Sending

```bash
# Generate personalized cover letter
POST /application/generate
Content-Type: application/json
Body: {
  "resume_data": {...},
  "job_data": {...},
  "match_data": {...},
  "resume_file_path": "/path/to/resume.pdf"
}

# Send application
POST /application/send
Content-Type: application/json
Body: {
  "job_opportunity_id": 1,
  "user_approved": true
}
```

### User Preferences

```bash
# Get preferences
GET /preferences

# Update preferences
PUT /preferences
Content-Type: application/json
Body: {
  "min_confidence_threshold": 0.75,
  "company_whitelist": ["Wells Fargo", "Microsoft"],
  "job_title_include": ["Developer", "Engineer"]
}
```

### Monitoring

```bash
# Check monitoring status
GET /monitor/status

# Manually check emails
POST /monitor/check

# Get statistics
GET /stats
```

## Configuration Options

### Matching Algorithm

| Setting | Default | Description |
|---------|---------|-------------|
| `min_confidence_threshold` | 0.70 | Minimum confidence (0.0-1.0) to auto-apply |
| `skill_match_weight` | 0.40 | Weight for skill matching in score |
| `experience_match_weight` | 0.30 | Weight for experience level match |
| `role_alignment_weight` | 0.30 | Weight for job title alignment |

### Application Sending

| Setting | Default | Description |
|---------|---------|-------------|
| `require_manual_approval` | false | Require user approval before sending |
| `max_applications_per_day` | 5 | Maximum applications per day |
| `rate_limit_seconds` | 5 | Delay between email sends |
| `use_llm_cover_letter` | true | Use LLM for cover letter generation |

### User Filters

| Filter | Type | Description |
|--------|------|-------------|
| `company_whitelist` | List | Only apply to these companies |
| `company_blacklist` | List | Never apply to these companies |
| `job_title_include` | List | Only apply to matching job titles |
| `job_title_exclude` | List | Never apply to these job titles |
| `min_experience_years` | Int | Minimum required experience |

## Safety & Best Practices

### Safety Features

1. **Manual Approval Mode**: Set `require_manual_approval: true` to review all applications before sending
2. **Rate Limiting**: Default 5 seconds between emails to avoid spam filters
3. **Daily Limits**: Maximum 5 applications per day by default
4. **Company Filters**: Whitelist/blacklist specific companies
5. **Duplicate Prevention**: System checks for already-applied positions
6. **Comprehensive Logging**: All applications tracked with timestamps and details

### Testing Before Full Deployment

```bash
# 1. Start with manual approval enabled
set APP_REQUIRE_MANUAL_APPROVAL=true

# 2. Test with low confidence threshold
set MATCHING_MIN_CONFIDENCE_THRESHOLD=0.50

# 3. Use a test email address
set EMAIL_IMAP_EMAIL=test@example.com

# 4. Monitor logs carefully
tail -f logs/application.log

# 5. Send a single test application
# Review results before enabling automation
```

### Email Compliance

- Ensure you have permission to send applications
- Respect email provider rate limits
- Review SMTP service terms of service
- Maintain detailed logs for audit purposes
- Consider using a dedicated email account

## Database Schema

### Key Tables

- **resumes** - Parsed resume data with extracted skills and experience
- **job_opportunities** - Detected job opportunities from emails
- **job_applications** - Sent applications with match scores
- **email_logs** - Audit log of all emails sent
- **user_preferences** - User-specific filters and settings
- **application_logs** - Comprehensive activity logging

## Troubleshooting

### Issue: "Email credentials not found"

```bash
# Solution: Check .env file and SMTP settings
# For Gmail API:
# 1. Ensure credentials.json exists
# 2. First run will prompt for authorization
# 3. Check token.pickle is created
```

### Issue: "Resume parsing failed"

```bash
# Solution: Check file format and content
# 1. Ensure PDF is readable (not image-based)
# 2. DOCX files must be valid Office format
# 3. Check file size < 10MB
```

### Issue: "Low confidence scores"

```bash
# Solution: Adjust matching weights
# 1. Lower min_confidence_threshold
# 2. Increase skill_match_weight if you have broad skills
# 3. Decrease role_alignment_weight if switching roles
```

### Issue: "Applications not sending"

```bash
# Solution: Check SMTP configuration
# 1. Verify sender email and password
# 2. Check SMTP host and port
# 3. Disable 2FA or use app-specific password for Gmail
# 4. Check firewall allows SMTP port
```

## Logs

Application logs are stored in `./logs/application.log`:

```
2024-01-15 10:30:22 INFO Starting Job Application Automation System v1.0.0
2024-01-15 10:30:25 INFO Found 3 job opportunities
2024-01-15 10:30:30 INFO Application sent successfully to careers@company.com
2024-01-15 10:30:32 INFO Database connection established
```

## Performance Optimization

- **Batch Processing**: Process multiple jobs in single API call
- **Caching**: Cache parsed resumes to avoid re-parsing
- **Connection Pooling**: Database connections reused efficiently
- **Async Email**: Send emails asynchronously without blocking
- **Background Tasks**: Email monitoring runs in background

## Future Enhancements

- [ ] LinkedIn integration for job discovery
- [ ] Indeed.com job scraping
- [ ] Interview scheduling automation
- [ ] Salary negotiation suggestions
- [ ] Job market analytics
- [ ] Mobile app for approvals
- [ ] Multi-language support
- [ ] Webhook integrations

## Support & Contributing

For issues, questions, or contributions:

1. Check the troubleshooting section
2. Review API documentation at `/docs`
3. Check application logs in `./logs/`
4. File an issue with detailed description

## License

This project is provided as-is for personal use.

## Disclaimer

⚠️ **Important**: This system automatically sends emails on your behalf. Use responsibly:

- Always review applications before sending (manual approval recommended)
- Ensure compliance with email provider terms
- Respect company application guidelines
- Check local laws regarding automated email systems
- Monitor for failures and adjust settings accordingly

---

**Version**: 1.0.0  
**Last Updated**: January 2025
