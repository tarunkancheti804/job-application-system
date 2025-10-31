# Quick Start Guide

Get up and running with the Job Application Automation System in 10 minutes.

## Prerequisites

- Python 3.9+
- PostgreSQL (or use in-memory SQLite for testing)
- SMTP credentials (Gmail, SendGrid, etc.) or Gmail API credentials

## Step 1: Install (2 minutes)

```bash
# Clone and navigate
git clone <repository-url>
cd job-application-system

# Run setup script
bash setup.sh

# Activate virtual environment
source venv/bin/activate  # Linux/Mac
# or
venv\Scripts\activate     # Windows
```

## Step 2: Configure (3 minutes)

Edit `.env` file:

```env
# Most important: Database
DB_DATABASE_URL=postgresql://localhost/job_applications

# Email setup - choose one:
# Option A: Gmail IMAP
EMAIL_IMAP_ENABLED=true
EMAIL_IMAP_EMAIL=your-email@gmail.com
EMAIL_IMAP_PASSWORD=your-app-specific-password

# Or Option B: SMTP (any provider)
# EMAIL_IMAP_ENABLED=false
# (Configure SMTP in application code)

# Matching settings
MATCHING_MIN_CONFIDENCE_THRESHOLD=0.70

# Application sending
APP_REQUIRE_MANUAL_APPROVAL=true  # Start safe!
APP_MAX_APPLICATIONS_PER_DAY=5

# LLM for cover letters (optional)
LLM_PROVIDER=anthropic
LLM_ANTHROPIC_API_KEY=your-key-here
```

## Step 3: Database Setup (2 minutes)

```bash
# Create database
createdb job_applications

# Initialize schema
python -c "from models import Base; from sqlalchemy import create_engine; Base.metadata.create_all(create_engine('postgresql://localhost/job_applications'))"
```

## Step 4: Test & Run (3 minutes)

```bash
# Test configuration
python cli.py config test-db
python cli.py config test-email --host smtp.gmail.com --port 587

# Start server
python -m uvicorn main:app --reload

# In browser: http://localhost:8000/docs
```

## Step 5: Upload Your Resume

```bash
# Using CLI
python cli.py resume parse your_resume.pdf

# Or using API
# POST to http://localhost:8000/resume/upload
```

## Step 6: Test with Sample Email

Create a file `sample_email.txt`:

```
Subject: Hiring: Senior .NET Developer at TechCorp

Dear Candidate,

We are hiring for the following position:

Position: Senior .NET Developer
Company: TechCorp
Location: New York, NY (Remote available)
Salary: $120,000 - $160,000

About the Role:
We are looking for an experienced .NET developer to join our team.

Required Skills:
- C# and .NET 6+
- ASP.NET Core
- Azure
- SQL Server
- Microservices architecture
- 5+ years experience

Responsibilities:
- Develop and maintain enterprise applications
- Design scalable solutions
- Lead technical discussions
- Mentor junior developers

Requirements:
- Bachelor's degree in Computer Science
- 5+ years of professional development experience
- Experience with cloud platforms

Application Deadline: February 15, 2024

To apply, send your resume to: careers@techcorp.com

Best regards,
TechCorp Recruitment
```

Test extraction:

```bash
python cli.py job detect sample_email.txt --subject "Hiring: Senior .NET Developer at TechCorp"
```

## Typical Workflow

### For Automated Applications

```
1. Upload resume via API or CLI
   └─ System parses and extracts skills, experience

2. Monitor email inbox (runs in background)
   └─ System checks for job opportunities every 30 minutes

3. For each job found:
   └─ Extract job details
   └─ Match against resume (skill, experience, role)
   └─ If confidence > threshold, trigger application

4. Generate cover letter (using LLM or template)

5. With manual approval enabled:
   └─ Review generated application
   └─ Approve or reject
   └─ If approved, send email with resume

6. Log all actions for audit trail
```

### For Testing

```bash
# 1. Parse your resume
python cli.py resume parse ~/Downloads/resume.pdf -o resume_data.json

# 2. Create test job JSON
# (See sample_job.json below)

# 3. Test matching
python cli.py job match resume_data.json sample_job.json

# 4. Check match score
# If > 70% (default threshold), you'll get recommendation to apply
```

## Sample Job JSON

Create `sample_job.json`:

```json
{
  "job_title": "Senior .NET Developer",
  "company_name": "TechCorp",
  "job_description": "Looking for experienced .NET developer...",
  "required_skills": ["C#", ".NET", "Azure", "SQL Server"],
  "required_qualifications": [
    "Bachelor's degree in Computer Science",
    "5+ years experience"
  ],
  "experience_level_required": "senior",
  "location": "New York, NY",
  "remote_available": true,
  "salary_range": "$120,000 - $160,000",
  "apply_email": "careers@techcorp.com",
  "apply_name": "HR Team"
}
```

## Common Commands

### Resume Management

```bash
# Parse resume
python cli.py resume parse resume.pdf

# Validate resume
python cli.py resume validate resume.pdf
```

### Job Operations

```bash
# Detect jobs from email file
python cli.py job detect email.txt

# Match resume against job
python cli.py job match resume.json job.json
```

### Configuration

```bash
# Show current config
python cli.py config show

# Test email
python cli.py config test-email

# Test database
python cli.py config test-db

# Initialize database
python cli.py config init-db
```

### System Health

```bash
# Check system health
python cli.py health

# Show version
python cli.py version
```

## API Endpoints Quick Reference

```bash
# Upload resume
curl -X POST "http://localhost:8000/resume/upload" \
  -H "Content-Type: multipart/form-data" \
  -F "file=@resume.pdf"

# Detect job from email
curl -X POST "http://localhost:8000/jobs/detect" \
  -H "Content-Type: application/json" \
  -d '{
    "email_subject": "Hiring: Senior Developer",
    "email_body": "..."
  }'

# Match job against resume
curl -X POST "http://localhost:8000/match/analyze" \
  -H "Content-Type: application/json" \
  -d '{
    "resume_data": {...},
    "job_data": {...}
  }'

# Get preferences
curl "http://localhost:8000/preferences"

# Update preferences
curl -X PUT "http://localhost:8000/preferences" \
  -H "Content-Type: application/json" \
  -d '{
    "min_confidence_threshold": 0.75,
    "company_whitelist": ["Microsoft", "Google"]
  }'
```

## Troubleshooting

### Email Not Connecting

```bash
# For Gmail:
# 1. Enable 2FA
# 2. Create app-specific password
# 3. Use app-specific password, not regular password

# Test connection
python cli.py config test-email \
  --host smtp.gmail.com \
  --port 587 \
  --email your-email@gmail.com \
  --password your-app-password
```

### Resume Not Parsing

```bash
# Check file format
python cli.py resume validate resume.pdf

# Try text extraction
python -c "
import pdfplumber
with pdfplumber.open('resume.pdf') as pdf:
    for page in pdf.pages:
        print(page.extract_text()[:500])
"
```

### Low Match Scores

```bash
# Lower threshold temporarily
# Edit .env:
MATCHING_MIN_CONFIDENCE_THRESHOLD=0.60

# Or adjust weights
MATCHING_SKILL_MATCH_WEIGHT=0.50
MATCHING_EXPERIENCE_MATCH_WEIGHT=0.25
MATCHING_ROLE_ALIGNMENT_WEIGHT=0.25
```

## Next Steps

1. **Read Full Documentation**: See `README.md` for complete guide
2. **Enable Manual Approval**: Start with `APP_REQUIRE_MANUAL_APPROVAL=true`
3. **Set Company Filters**: Use whitelist/blacklist to control where to apply
4. **Monitor Logs**: Check `logs/application.log` regularly
5. **Test Thoroughly**: Send a few test applications manually first
6. **Gradual Automation**: Once comfortable, enable auto-send with good match scores

## Support

- **API Docs**: http://localhost:8000/docs
- **CLI Help**: `python cli.py --help`
- **Check Logs**: `tail -f logs/application.log`

---

**Tips for Best Results:**

✅ Start with manual approval enabled  
✅ Set confidence threshold to 70%+ for quality matches  
✅ Review generated cover letters before sending  
✅ Monitor for 1 week before enabling full automation  
✅ Adjust matching weights based on your preferences  
✅ Keep resume updated with latest skills and experience  
✅ Use company whitelist to focus on target companies  

**Safety First:**
- Always review applications before sending
- Use rate limiting to avoid spam filters
- Respect email provider terms of service
- Monitor application logs daily
- Start with 1-2 manual applications as test

Happy job hunting! 🚀
