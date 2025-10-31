#!/bin/bash
# Setup script for Job Application Automation System

set -e

echo "=========================================="
echo "Job Application Automation System - Setup"
echo "=========================================="
echo ""

# Check Python version
echo "Checking Python version..."
python_version=$(python3 --version 2>&1 | awk '{print $2}')
echo "Python version: $python_version"

required_version="3.9"
if ! python3 -c "import sys; exit(0 if sys.version_info >= (3, 9) else 1)"; then
    echo "❌ Python 3.9+ required"
    exit 1
fi

echo "✅ Python version OK"
echo ""

# Create virtual environment
echo "Creating virtual environment..."
if [ ! -d "venv" ]; then
    python3 -m venv venv
    echo "✅ Virtual environment created"
else
    echo "⚠️  Virtual environment already exists"
fi

# Activate virtual environment
echo "Activating virtual environment..."
source venv/bin/activate

# Upgrade pip
echo "Upgrading pip..."
pip install --upgrade pip setuptools wheel > /dev/null 2>&1

# Install dependencies
echo "Installing dependencies..."
pip install -r requirements.txt

echo "✅ Dependencies installed"
echo ""

# Download spaCy model
echo "Downloading spaCy NLP model..."
python -m spacy download en_core_web_sm > /dev/null 2>&1
echo "✅ spaCy model downloaded"
echo ""

# Create necessary directories
echo "Creating application directories..."
mkdir -p storage/resumes
mkdir -p storage/temp
mkdir -p logs
mkdir -p config
echo "✅ Directories created"
echo ""

# Create .env file if not exists
if [ ! -f ".env" ]; then
    echo "Creating .env file..."
    cat > .env << 'EOF'
# Database Configuration
DB_DATABASE_URL=postgresql://user:password@localhost:5432/job_applications

# Email Configuration
EMAIL_GMAIL_ENABLED=true
EMAIL_GMAIL_CREDENTIALS_FILE=credentials.json
EMAIL_CHECK_INTERVAL_MINUTES=30

# Resume Configuration
RESUME_STORAGE_PATH=./storage/resumes

# Matching Configuration
MATCHING_MIN_CONFIDENCE_THRESHOLD=0.70
MATCHING_SKILL_MATCH_WEIGHT=0.40
MATCHING_EXPERIENCE_MATCH_WEIGHT=0.30
MATCHING_ROLE_ALIGNMENT_WEIGHT=0.30

# Application Configuration
APP_REQUIRE_MANUAL_APPROVAL=false
APP_MAX_APPLICATIONS_PER_DAY=5

# LLM Configuration
LLM_PROVIDER=anthropic
LLM_ANTHROPIC_API_KEY=your-api-key-here

# API Configuration
API_HOST=0.0.0.0
API_PORT=8000
DEBUG=false
ENVIRONMENT=development
EOF
    echo "✅ .env file created"
    echo "⚠️  Please update .env with your configuration"
else
    echo "⚠️  .env file already exists"
fi

echo ""
echo "=========================================="
echo "Setup Complete!"
echo "=========================================="
echo ""
echo "Next steps:"
echo "1. Update .env file with your configuration"
echo "2. Set up database: createdb job_applications"
echo "3. Start the server: python -m uvicorn main:app --reload"
echo "4. Access API docs: http://localhost:8000/docs"
echo ""
