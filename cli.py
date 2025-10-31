#!/usr/bin/env python3
"""
CLI Tool for Job Application Automation System
Provides command-line interface for system management and operations
"""
import click
import json
import os
from pathlib import Path
from typing import Optional
import logging
from datetime import datetime
from tabulate import tabulate

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Import system modules
from config import settings
from resume_parser import ResumeParser, ResumeToDict
from job_matcher import JobMatcher
from email_monitor import JobEmailExtractor


@click.group()
def cli():
    """Job Application Automation System CLI"""
    pass


@cli.group()
def resume():
    """Resume management commands"""
    pass


@cli.group()
def job():
    """Job opportunity commands"""
    pass


@cli.group()
def application():
    """Application management commands"""
    pass


@cli.group()
def config():
    """Configuration management commands"""
    pass


# ==================== RESUME COMMANDS ====================

@resume.command('parse')
@click.argument('file_path', type=click.Path(exists=True))
@click.option('--output', '-o', type=click.Path(), help='Output JSON file')
def parse_resume(file_path: str, output: Optional[str]):
    """Parse resume file and extract information"""
    click.echo(f"📄 Parsing resume: {file_path}")
    
    try:
        parser = ResumeParser()
        parsed_data = parser.parse_file(file_path)
        
        if not parsed_data.get('success'):
            click.echo(f"❌ Error: {parsed_data.get('error')}", err=True)
            return
        
        # Display results
        click.echo("\n✅ Resume parsed successfully!\n")
        
        # Contact info
        contact = parsed_data.get('contact_info', {})
        if contact:
            click.echo("📋 Contact Information:")
            click.echo(f"  Name: {contact.get('name', 'N/A')}")
            click.echo(f"  Email: {contact.get('email', 'N/A')}")
            click.echo(f"  Phone: {contact.get('phone', 'N/A')}")
            click.echo()
        
        # Experience
        experience = parsed_data.get('experience', [])
        if experience:
            click.echo("💼 Experience:")
            for exp in experience[:5]:
                click.echo(f"  • {exp.get('title')} at {exp.get('company')} ({exp.get('dates')})")
            click.echo()
        
        # Skills
        skills = parsed_data.get('skills', {})
        if skills.get('technical'):
            click.echo("🔧 Technical Skills:")
            for skill in skills.get('technical', [])[:10]:
                click.echo(f"  • {skill}")
            click.echo()
        
        # Save to file if requested
        if output:
            with open(output, 'w') as f:
                json.dump(parsed_data, f, indent=2)
            click.echo(f"💾 Results saved to: {output}")
        
    except Exception as e:
        click.echo(f"❌ Error: {e}", err=True)


@resume.command('validate')
@click.argument('file_path', type=click.Path(exists=True))
def validate_resume(file_path: str):
    """Validate resume file format and content"""
    click.echo(f"🔍 Validating resume: {file_path}")
    
    file_path = Path(file_path)
    
    # Check file exists
    if not file_path.exists():
        click.echo("❌ File not found", err=True)
        return
    
    # Check file size
    file_size = file_path.stat().st_size / (1024 * 1024)
    if file_size > 10:
        click.echo(f"❌ File too large: {file_size:.1f}MB (max 10MB)", err=True)
        return
    
    # Check file extension
    supported_formats = settings.resume.supported_formats
    file_ext = file_path.suffix.lower().lstrip('.')
    if file_ext not in supported_formats:
        click.echo(f"❌ Unsupported format: {file_ext}. Supported: {', '.join(supported_formats)}", err=True)
        return
    
    # Try to parse
    try:
        parser = ResumeParser()
        parsed_data = parser.parse_file(str(file_path))
        
        if parsed_data.get('success'):
            click.echo("✅ Resume is valid")
            
            # Show summary
            click.echo(f"   Name: {parsed_data.get('contact_info', {}).get('name', 'N/A')}")
            click.echo(f"   File: {file_path.name}")
            click.echo(f"   Size: {file_size:.1f}MB")
            click.echo(f"   Format: {file_ext.upper()}")
            click.echo(f"   Experience: {parsed_data.get('years_of_experience', 0)} years")
        else:
            click.echo(f"⚠️  Warning: {parsed_data.get('error')}")
    
    except Exception as e:
        click.echo(f"❌ Error: {e}", err=True)


# ==================== JOB COMMANDS ====================

@job.command('detect')
@click.argument('email_file', type=click.Path(exists=True))
@click.option('--subject', '-s', help='Email subject line')
def detect_job(email_file: str, subject: Optional[str]):
    """Detect job opportunities from email file"""
    click.echo(f"📧 Analyzing email: {email_file}")
    
    try:
        # Read email file
        with open(email_file, 'r') as f:
            email_body = f.read()
        
        if not subject:
            subject = "[No Subject]"
        
        # Extract job
        extractor = JobEmailExtractor()
        job_data = extractor.extract_from_text(email_body, subject)
        
        if not job_data:
            click.echo("❌ No job opportunity detected in email")
            return
        
        # Display results
        click.echo("\n✅ Job opportunity detected!\n")
        click.echo(f"🏢 Company: {job_data.get('company_name')}")
        click.echo(f"💼 Position: {job_data.get('job_title')}")
        click.echo(f"📍 Location: {job_data.get('location', 'Not specified')}")
        click.echo(f"🌐 Remote: {'Yes' if job_data.get('remote_available') else 'No'}")
        click.echo(f"📧 Apply to: {job_data.get('apply_email', 'Not specified')}")
        click.echo(f"📊 Confidence: {job_data.get('confidence', 0):.0%}")
        
        if job_data.get('required_skills'):
            click.echo(f"\n🔧 Required Skills:")
            for skill in job_data.get('required_skills', [])[:5]:
                click.echo(f"  • {skill}")
        
    except Exception as e:
        click.echo(f"❌ Error: {e}", err=True)


@job.command('match')
@click.argument('resume_json', type=click.Path(exists=True))
@click.argument('job_json', type=click.Path(exists=True))
def match_job(resume_json: str, job_json: str):
    """Match resume against job opportunity"""
    click.echo("🔄 Matching resume against job...\n")
    
    try:
        # Load resume data
        with open(resume_json, 'r') as f:
            resume_data = json.load(f)
        
        # Load job data
        with open(job_json, 'r') as f:
            job_data = json.load(f)
        
        # Run matcher
        matcher = JobMatcher()
        match_result = matcher.match_job(resume_data, job_data)
        
        if not match_result:
            click.echo("❌ Error during matching")
            return
        
        # Display results
        score = match_result.get('confidence_score', 0)
        level = match_result.get('confidence_level', 'UNKNOWN')
        
        # Color code based on score
        if score >= 0.8:
            color = 'green'
        elif score >= 0.7:
            color = 'yellow'
        else:
            color = 'red'
        
        click.secho(f"Match Score: {score:.0%} ({level})", fg=color, bold=True)
        
        click.echo(f"\n📊 Breakdown:")
        click.echo(f"  Skills Match: {match_result.get('skill_match_percentage', 0):.0f}%")
        click.echo(f"  Experience Match: {match_result.get('experience_match_percentage', 0):.0f}%")
        click.echo(f"  Role Alignment: {match_result.get('role_alignment_percentage', 0):.0f}%")
        
        click.echo(f"\n📝 Explanation:")
        click.echo(f"  {match_result.get('explanation', 'N/A')}")
        
        if match_result.get('matched_skills'):
            click.echo(f"\n✅ Matched Skills:")
            for skill in match_result.get('matched_skills', [])[:5]:
                click.echo(f"  • {skill}")
        
        if match_result.get('missing_skills'):
            click.echo(f"\n❌ Missing Skills:")
            for skill in match_result.get('missing_skills', [])[:5]:
                click.echo(f"  • {skill}")
        
        # Recommendation
        click.echo()
        if match_result.get('match_successful'):
            click.secho("✅ Recommended for application", fg='green', bold=True)
        else:
            click.secho("⚠️  Consider your fit before applying", fg='yellow', bold=True)
    
    except Exception as e:
        click.echo(f"❌ Error: {e}", err=True)


# ==================== APPLICATION COMMANDS ====================

@application.command('list')
@click.option('--status', '-s', help='Filter by status')
@click.option('--limit', '-l', default=10, help='Number of results')
def list_applications(status: Optional[str], limit: int):
    """List recent applications"""
    click.echo("📋 Recent Applications:\n")
    
    # This would query from database in production
    # For now, show example
    
    applications = [
        ["2024-01-15 10:30", "Senior .NET Developer", "Wells Fargo", "0.85", "SENT"],
        ["2024-01-15 09:15", "Full Stack Engineer", "Microsoft", "0.72", "SENT"],
        ["2024-01-14 14:45", "Backend Developer", "Google", "0.61", "REJECTED"],
    ]
    
    headers = ["Date", "Position", "Company", "Match", "Status"]
    click.echo(tabulate(applications[:limit], headers=headers, tablefmt="grid"))


@application.command('approve')
@click.argument('application_id', type=int)
def approve_application(application_id: int):
    """Approve application for sending"""
    click.echo(f"✅ Application {application_id} approved")
    # Would update database in production


@application.command('send')
@click.argument('application_id', type=int)
def send_application(application_id: int):
    """Send approved application"""
    click.echo(f"📧 Sending application {application_id}...")
    # Would send email in production


# ==================== CONFIG COMMANDS ====================

@config.command('show')
def show_config():
    """Show current configuration"""
    click.echo("⚙️  Current Configuration:\n")
    
    config_data = [
        ["Environment", settings.environment],
        ["Debug Mode", settings.debug],
        ["Min Confidence", f"{settings.matching.min_confidence_threshold:.0%}"],
        ["Manual Approval", settings.application.require_manual_approval],
        ["Max Apps/Day", settings.application.max_applications_per_day],
        ["Email Check Interval", f"{settings.email.check_interval_minutes} min"],
        ["API Host", f"{settings.api_host}:{settings.api_port}"],
        ["Database", settings.database.database_url.split('@')[1] if '@' in settings.database.database_url else "N/A"],
    ]
    
    click.echo(tabulate(config_data, headers=["Setting", "Value"], tablefmt="grid"))


@config.command('test-email')
@click.option('--host', prompt=True, help='SMTP host')
@click.option('--port', prompt=True, type=int, help='SMTP port')
@click.option('--email', prompt=True, help='Email address')
@click.option('--password', prompt=True, hide_input=True, help='Password')
def test_email_config(host: str, port: int, email: str, password: str):
    """Test email configuration"""
    click.echo("🔌 Testing email connection...\n")
    
    try:
        import smtplib
        
        server = smtplib.SMTP(host, port)
        server.starttls()
        server.login(email, password)
        server.quit()
        
        click.echo("✅ Email configuration is valid!")
        
    except smtplib.SMTPAuthenticationError:
        click.echo("❌ Authentication failed. Check email and password.", err=True)
    except Exception as e:
        click.echo(f"❌ Error: {e}", err=True)


@config.command('test-db')
def test_db_config():
    """Test database configuration"""
    click.echo("🔌 Testing database connection...\n")
    
    try:
        from sqlalchemy import create_engine
        
        engine = create_engine(settings.database.database_url)
        with engine.connect() as conn:
            click.echo("✅ Database connection is valid!")
    
    except Exception as e:
        click.echo(f"❌ Error: {e}", err=True)


@config.command('init-db')
def init_database():
    """Initialize database schema"""
    click.echo("🗄️  Initializing database...\n")
    
    try:
        from models import Base
        from sqlalchemy import create_engine
        
        engine = create_engine(settings.database.database_url)
        Base.metadata.create_all(engine)
        
        click.echo("✅ Database initialized successfully!")
        
    except Exception as e:
        click.echo(f"❌ Error: {e}", err=True)


# ==================== UTILITY COMMANDS ====================

@cli.command()
def version():
    """Show version information"""
    click.echo(f"{settings.app_name} v{settings.app_version}")


@cli.command()
def health():
    """Check system health"""
    click.echo("🏥 System Health Check:\n")
    
    checks = []
    
    # Check Python
    import sys
    checks.append(["Python", f"✅ {sys.version.split()[0]}", True])
    
    # Check dependencies
    try:
        import sqlalchemy
        checks.append(["SQLAlchemy", "✅ Installed", True])
    except:
        checks.append(["SQLAlchemy", "❌ Missing", False])
    
    # Check directories
    dirs_ok = all(Path(d).exists() for d in ["storage", "logs"])
    checks.append(["Directories", "✅ OK" if dirs_ok else "❌ Missing", dirs_ok])
    
    # Check configuration
    config_ok = Path(".env").exists()
    checks.append(["Configuration", "✅ .env found" if config_ok else "⚠️  .env missing", True])
    
    for check, status, _ in checks:
        click.echo(f"  {status} {check}")


if __name__ == '__main__':
    cli()
