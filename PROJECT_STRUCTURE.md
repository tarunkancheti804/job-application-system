# Project Structure & File Documentation

## Directory Layout

```
job-application-system/
├── main.py                      # FastAPI application entry point
├── config.py                    # Configuration management
├── models.py                    # SQLAlchemy database models
├── resume_parser.py             # Resume parsing and extraction
├── job_matcher.py               # Job matching algorithm
├── application_generator.py     # Cover letter & email generation
├── email_monitor.py             # Email monitoring and job detection
├── cli.py                       # Command-line interface
│
├── requirements.txt             # Python dependencies
├── setup.sh                     # Setup automation script
│
├── README.md                    # Full documentation
├── QUICKSTART.md                # Quick start guide
│
├── storage/
│   ├── resumes/                 # Uploaded resume files
│   └── temp/                    # Temporary files
├── logs/
│   └── application.log          # Application logs
├── config/
│   └── (user configuration files)
│
└── .env                         # Environment variables (created by setup)
```

## File Documentation

### Core Application Files

#### `main.py` (500 lines)
**Purpose**: Main FastAPI application with REST API endpoints

**Key Features**:
- Health check and system status endpoints
- Resume upload and parsing endpoint
- Job detection from email content
- Job matching analysis (single and batch)
- Application generation and sending
- User preferences management
- Email monitoring controls
- Statistics and metrics

**Endpoints** (18 total):
- `GET /health` - Health check
- `POST /resume/upload` - Upload resume
- `POST /jobs/detect` - Detect jobs from email
- `POST /match/analyze` - Match single job
- `POST /match/batch` - Batch match jobs
- `POST /application/generate` - Generate cover letter
- `POST /application/send` - Send application
- `GET /applications/history` - Get sent applications
- `GET /preferences` - Get user preferences
- `PUT /preferences` - Update preferences
- `GET /monitor/status` - Get monitoring status
- `POST /monitor/check` - Manual email check
- `GET /stats` - System statistics
- And more...

#### `config.py` (180 lines)
**Purpose**: Centralized configuration management

**Modules**:
- `DatabaseSettings` - PostgreSQL/MongoDB configuration
- `EmailSettings` - Gmail API and IMAP settings
- `ResumeSettings` - Resume parsing configuration
- `MatchingSettings` - Job matching algorithm weights
- `ApplicationSettings` - Email sending preferences
- `LLMSettings` - Language model configuration
- `UserPreferences` - User-specific filters
- `SecuritySettings` - Security and compliance
- `Settings` - Main settings class (combines all)

**Features**:
- Environment variable support
- Default values for all settings
- Nested configuration structure
- Easy to customize via .env file

#### `models.py` (300 lines)
**Purpose**: SQLAlchemy database models

**Tables** (8 total):
1. `Resume` - Parsed resume data
2. `JobOpportunity` - Detected job opportunities
3. `JobApplication` - Sent applications
4. `EmailLog` - Email activity log
5. `UserPreference` - User settings
6. `ApplicationLog` - Audit trail
7. `ApplicationStatus` - Status enumeration
8. `MatchConfidence` - Confidence levels

**Features**:
- Full relationship mapping
- JSON field support for complex data
- Audit timestamp tracking
- Status enumerations
- Comprehensive field documentation

### Core Processing Modules

#### `resume_parser.py` (450 lines)
**Purpose**: Parse resumes in multiple formats and extract structured data

**Classes**:
- `ResumeParser` - Main parser with multiple format support
- `ResumeToDict` - Convert parsed data to database format

**Supported Formats**:
- PDF (via pdfplumber)
- DOCX (via python-docx)
- DOC (via python-docx)
- TXT (plain text)

**Extraction Methods**:
- `_extract_contact_info()` - Name, email, phone, URLs
- `_extract_section()` - Find specific resume sections
- `_extract_experience()` - Job history with dates
- `_extract_education()` - Degrees and certifications
- `_extract_skills()` - Technical and soft skills categorized
- `_extract_certifications()` - Professional certifications
- `_calculate_years_of_experience()` - Experience estimation

**Skills Extracted**:
- Programming languages
- Frameworks (.NET, React, Angular, etc.)
- Databases
- Cloud platforms (Azure, AWS, GCP)
- DevOps tools
- General tools

#### `job_matcher.py` (380 lines)
**Purpose**: Match job opportunities against candidate resume

**Classes**:
- `JobMatcher` - Single job matching with scoring
- `BatchMatcher` - Multiple job batch processing

**Matching Algorithm**:
- **Skill Match** (40% weight): Keyword matching against required skills
- **Experience Match** (30% weight): Years of experience comparison
- **Role Alignment** (30% weight): Job title similarity matching

**Scoring**:
- 0.0-1.0 confidence score
- Confidence levels: HIGH (80%+), MEDIUM (70-79%), LOW (<70%)
- Detailed breakdown by component
- Human-readable explanations

**Features**:
- Fuzzy matching for skill variations
- Semantic similarity calculation
- Experience level parsing
- Role category matching
- Missing skills identification

#### `email_monitor.py` (550 lines)
**Purpose**: Monitor email for job opportunities and extract details

**Classes**:
- `JobEmailExtractor` - Extract job details from email
- `EmailMonitor` - Main email monitoring service

**Extraction Methods**:
- `_extract_job_title()` - Parse job title from subject/content
- `_extract_company_name()` - Identify company
- `_extract_qualifications()` - Find required qualifications
- `_extract_skills()` - Extract required technical skills
- `_extract_responsibilities()` - Job duties/responsibilities
- `_extract_experience_level()` - Seniority level required
- `_extract_location()` - Job location
- `_detect_remote()` - Remote work availability
- `_extract_salary()` - Salary range if available
- `_extract_deadline()` - Application deadline
- `_extract_apply_email()` - Where to send application
- `_extract_job_url()` - Job posting URL

**Features**:
- Regex-based extraction patterns
- Multi-keyword detection for reliability
- Confidence scoring for extraction quality
- Email validation
- Pattern matching with fallbacks

#### `application_generator.py` (400 lines)
**Purpose**: Generate personalized cover letters and send applications

**Classes**:
- `CoverLetterGenerator` - Generate cover letters (template or LLM)
- `EmailSender` - Send emails via SMTP
- `ApplicationManager` - Orchestrate entire process

**Cover Letter Generation**:
- Template-based: Professional template with variable substitution
- LLM-based: Uses Claude/GPT for personalized letters
- Fallback mechanism for robustness
- Parameters extracted from resume and job

**Email Sending**:
- SMTP protocol support
- Rate limiting between sends
- Resume attachment support
- Message-ID generation
- Error handling and logging
- Batch sending capability

**Features**:
- TLS/SSL support
- Authentication error handling
- SMTP exception handling
- Attachment size limits
- Message formatting
- Delivery logging

### CLI & Support

#### `cli.py` (600 lines)
**Purpose**: Command-line interface for system management

**Command Groups**:
- `resume` - Resume management (parse, validate)
- `job` - Job operations (detect, match)
- `application` - Application management (list, approve, send)
- `config` - Configuration operations (show, test, init)

**Utilities**:
- `health` - System health check
- `version` - Version information

**Features**:
- Colored output with status indicators
- Table formatting for results
- Progress feedback
- File input/output
- Configuration testing
- Database initialization

### Documentation

#### `README.md` (500 lines)
**Complete documentation** including:
- Project overview and features
- System architecture diagram
- Installation instructions
- Configuration guide
- API endpoint reference
- Safety guidelines
- Troubleshooting
- Performance optimization
- Future enhancements

#### `QUICKSTART.md` (350 lines)
**Quick start guide** with:
- 10-minute setup steps
- Configuration examples
- Database setup
- Testing procedures
- Sample JSON files
- Common commands
- Troubleshooting tips
- Safety recommendations

#### `setup.sh`
**Automated setup script** that:
- Checks Python version
- Creates virtual environment
- Installs dependencies
- Downloads NLP models
- Creates directories
- Generates .env file

#### `requirements.txt`
**Python dependencies** (25 packages):
- FastAPI and Uvicorn
- SQLAlchemy and Database drivers
- Email and IMAP libraries
- PDF and Document parsing
- NLP (spaCy)
- LLM integrations (Claude, OpenAI)
- Utility libraries

## Data Flow Diagrams

### Resume Upload & Parsing

```
User Upload Resume
      ↓
[main.py] POST /resume/upload
      ↓
[resume_parser.py] ResumeParser.parse_file()
      ↓
Extract text (PDF/DOCX/TXT)
      ↓
Parse structured data:
  - Contact info
  - Experience
  - Education
  - Skills (categorized)
  - Certifications
  ↓
Store in database
      ↓
Return structured JSON
```

### Email Monitoring Flow

```
Gmail/IMAP Inbox
      ↓
[email_monitor.py] EmailMonitor.check_for_jobs()
      ↓
[email_monitor.py] JobEmailExtractor.extract_from_text()
      ↓
Extract from email:
  - Job title, company
  - Skills, qualifications
  - Location, salary
  - Application email
  ↓
Create JobOpportunity record
      ↓
[main.py] /jobs/detect endpoint
```

### Job Matching Flow

```
Resume Data + Job Data
      ↓
[job_matcher.py] JobMatcher.match_job()
      ↓
├─ Skill Matching (40%)
├─ Experience Matching (30%)
└─ Role Alignment (30%)
      ↓
Calculate weighted score (0.0-1.0)
      ↓
Classify: HIGH/MEDIUM/LOW
      ↓
Generate explanation
      ↓
Return match result
```

### Application Sending Flow

```
Matched Job
      ↓
[application_generator.py] ApplicationManager.prepare_application()
      ↓
├─ Generate cover letter
│  (Template or LLM)
├─ Create email message
└─ Prepare attachments
      ↓
[main.py] POST /application/send
      ↓
Check approval (if required)
      ↓
[application_generator.py] EmailSender.send_application()
      ↓
Send via SMTP
      ↓
Log result
      ↓
Return status
```

## Configuration Hierarchy

```
Environment (.env file)
      ↓
[config.py] Settings Classes
      ↓
├─ DatabaseSettings
├─ EmailSettings
├─ ResumeSettings
├─ MatchingSettings
├─ ApplicationSettings
├─ LLMSettings
├─ UserPreferences
└─ SecuritySettings
      ↓
[main.py] & Modules use settings
```

## Database Schema Overview

```
Resume
  ├─ id (PK)
  ├─ user_id (Unique)
  ├─ parsed_data (JSON)
  └─ technical_skills (JSON)

JobOpportunity
  ├─ id (PK)
  ├─ email_message_id (Unique)
  ├─ job_title
  ├─ company_name
  └─ required_skills (JSON)

JobApplication
  ├─ id (PK)
  ├─ resume_id (FK)
  ├─ opportunity_id (FK)
  ├─ confidence_score
  └─ status

EmailLog
  ├─ id (PK)
  ├─ application_id (FK)
  └─ message_id (Unique)

UserPreference
  ├─ id (PK)
  ├─ user_id (Unique)
  └─ filters (JSON)
```

## Integration Points

### External Services
- **Gmail API**: Email monitoring
- **IMAP**: Alternative email monitoring
- **SMTP**: Email sending
- **LLM API**: Cover letter generation (Claude/OpenAI)
- **PostgreSQL**: Data persistence
- **spaCy**: NLP processing

### API Integrations
- 18+ REST endpoints
- JSON request/response
- File upload support
- Background task support

## Performance Characteristics

| Operation | Time | Scalability |
|-----------|------|-------------|
| Parse resume | 1-3s | Linear with file size |
| Extract job email | 0.5-1s | Linear with email size |
| Match job | 0.1-0.5s | Linear with job count |
| Generate cover letter | 2-5s | Depends on LLM |
| Send email | 1-2s | Linear with attachments |
| Batch match 10 jobs | 1-5s | Linear with job count |

## Security Considerations

1. **Credentials**: Environment variables (.env)
2. **Database**: Connection pooling, prepared statements
3. **Email**: TLS/SSL, credential encryption
4. **Logging**: Audit trail of all actions
5. **File Upload**: Size validation, type validation
6. **Rate Limiting**: Per-day application limits

## Testing Coverage

**Recommended Tests**:
- Resume parsing (different formats)
- Job extraction (various email styles)
- Matching algorithm (edge cases)
- Email sending (SMTP errors)
- API endpoints (all paths)
- Configuration loading
- Database operations

---

**Total Lines of Code**: ~2,500+  
**Total Endpoints**: 18  
**Database Tables**: 8  
**Configuration Options**: 50+  
**Supported Formats**: 4 (PDF, DOCX, DOC, TXT)
