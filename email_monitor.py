"""
Email Monitoring Module
Monitors incoming emails for job opportunities using Gmail API or IMAP
"""
import re
import json
from typing import List, Dict, Optional, Tuple
from datetime import datetime, timedelta
from email.parser import Parser
import logging

logger = logging.getLogger(__name__)


class JobEmailExtractor:
    """Extract job opportunity details from emails"""
    
    # Common job-related keywords
    JOB_KEYWORDS = [
        'job', 'position', 'opening', 'vacancy', 'hire', 'recruit',
        'career', 'opportunity', 'role', 'placement', 'apply'
    ]
    
    # Keywords for job requirements
    REQUIREMENT_KEYWORDS = {
        'skills': ['skills', 'required', 'knowledge', 'experience', 'expertise'],
        'qualifications': ['qualification', 'qualified', 'must have', 'should have'],
        'experience': ['year', 'experience', 'background', 'experience level'],
    }
    
    def __init__(self):
        self.detected_jobs = []
    
    def extract_from_text(self, email_text: str, email_subject: str) -> Optional[Dict]:
        """
        Extract job opportunity from email text
        
        Args:
            email_text: Full email body text
            email_subject: Email subject line
            
        Returns:
            Dictionary with extracted job details or None if not a job email
        """
        
        # Check if this is likely a job opportunity email
        if not self._is_job_email(email_text, email_subject):
            return None
        
        try:
            job_data = {
                "job_title": self._extract_job_title(email_text, email_subject),
                "company_name": self._extract_company_name(email_text, email_subject),
                "job_description": self._extract_section(email_text, ['description', 'about']),
                "required_qualifications": self._extract_qualifications(email_text),
                "required_skills": self._extract_skills(email_text),
                "responsibilities": self._extract_responsibilities(email_text),
                "experience_level_required": self._extract_experience_level(email_text),
                "location": self._extract_location(email_text),
                "employment_type": self._extract_employment_type(email_text),
                "remote_available": self._detect_remote(email_text),
                "relocation_required": self._detect_relocation_required(email_text),
                "salary_range": self._extract_salary(email_text),
                "application_deadline": self._extract_deadline(email_text),
                "apply_email": self._extract_apply_email(email_text),
                "apply_name": self._extract_apply_contact_name(email_text),
                "job_url": self._extract_job_url(email_text),
                "confidence": self._calculate_extraction_confidence(job_data),
            }
            
            return job_data if job_data.get('confidence', 0) > 0.5 else None
            
        except Exception as e:
            logger.error(f"Error extracting job from email: {e}")
            return None
    
    def _is_job_email(self, email_text: str, subject: str) -> bool:
        """Check if email is likely about a job opportunity"""
        
        combined_text = (email_text + " " + subject).lower()
        
        # Count job keywords
        keyword_count = sum(1 for kw in self.JOB_KEYWORDS if kw in combined_text)
        
        if keyword_count < 2:
            return False
        
        # Exclude common non-job emails
        exclusions = ['unsubscribe', 'opt out', 'advertising', 'promotion', 'discount']
        if any(ex in combined_text for ex in exclusions):
            return False
        
        return True
    
    def _extract_job_title(self, text: str, subject: str) -> str:
        """Extract job title from email"""
        
        # Try to find from common patterns
        patterns = [
            r'(?:position|role|job|opening):\s*([^\n]+)',
            r'(?:we\'re hiring|now hiring|hiring for).*?([A-Z][^;.\n]+)',
            r'([A-Z][a-z\s]+(?:Engineer|Developer|Manager|Analyst|Architect|Lead|Senior|Junior))(?:\s+|$)',
        ]
        
        for pattern in patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                return match.group(1).strip()
        
        # Try to extract from subject
        if 'job' in subject.lower() or 'position' in subject.lower():
            # Remove common prefixes
            subject_clean = re.sub(r'^(FW:|RE:|FWD:|\[.+\])', '', subject).strip()
            return subject_clean
        
        return "Software Position"
    
    def _extract_company_name(self, text: str, subject: str) -> str:
        """Extract company name"""
        
        patterns = [
            r'(?:company|organization|employer):\s*([^\n]+)',
            r'(?:at|from)\s+([A-Z][a-zA-Z\s&]+?)(?:\s+(?:is hiring|is looking|needs))?',
        ]
        
        for pattern in patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                return match.group(1).strip()
        
        # Try from subject
        subject_words = subject.split()
        if len(subject_words) > 0:
            return subject_words[0]
        
        return "Company"
    
    def _extract_section(self, text: str, keywords: List[str]) -> str:
        """Extract a specific section from email"""
        
        lines = text.split('\n')
        capturing = False
        section_text = ""
        
        for line in lines:
            line_lower = line.lower()
            
            if any(kw in line_lower for kw in keywords):
                capturing = True
                section_text = line + "\n"
            elif capturing:
                if any(kw in line_lower for kw in ['requirement', 'qualification', 'deadline', 'application']):
                    break
                section_text += line + "\n"
        
        return section_text.strip()
    
    def _extract_qualifications(self, text: str) -> List[str]:
        """Extract required qualifications"""
        
        qualifications = []
        
        # Find qualifications section
        patterns = [
            r'qualifications?:?\s*\n(.+?)(?=\n\n|\nrequirement|\nskill|\napply)',
            r'must have:?(.+?)(?=\n\n|$)',
            r'requirements?:?\s*\n(.+?)(?=\n\n|\nqualification)',
        ]
        
        for pattern in patterns:
            match = re.search(pattern, text, re.IGNORECASE | re.DOTALL)
            if match:
                section = match.group(1)
                # Split by bullet points or newlines
                items = re.split(r'[\n\-\•]', section)
                qualifications = [item.strip() for item in items if item.strip() and len(item.strip()) > 5]
                if qualifications:
                    break
        
        return qualifications[:5]  # Return top 5
    
    def _extract_skills(self, text: str) -> List[str]:
        """Extract required technical skills"""
        
        skills = []
        
        # Common skill patterns
        tech_keywords = [
            'python', 'java', 'c#', 'javascript', 'typescript', 'sql', 'html', 'css',
            '.net', 'node.js', 'react', 'angular', 'vue', 'aws', 'azure', 'docker',
            'kubernetes', 'jenkins', 'git', 'mongodb', 'postgresql', 'linux', 'unix',
            'api', 'rest', 'microservices', 'agile', 'scrum'
        ]
        
        text_lower = text.lower()
        
        for skill in tech_keywords:
            if skill in text_lower:
                skills.append(skill)
        
        # Try to find "skills:" section
        match = re.search(r'skills?:?\s*\n(.+?)(?=\n\n|$)', text, re.IGNORECASE | re.DOTALL)
        if match:
            section = match.group(1)
            lines = section.split('\n')
            for line in lines[:5]:
                line_clean = re.sub(r'[\-\•\*]', '', line).strip()
                if line_clean and len(line_clean) > 2:
                    skills.append(line_clean)
        
        return list(set(skills))[:10]  # Return unique top 10
    
    def _extract_responsibilities(self, text: str) -> List[str]:
        """Extract key responsibilities"""
        
        responsibilities = []
        
        patterns = [
            r'responsibilities?:?\s*\n(.+?)(?=\n\n|\nqualification)',
            r'what you\'ll do:?(.+?)(?=\n\n|$)',
        ]
        
        for pattern in patterns:
            match = re.search(pattern, text, re.IGNORECASE | re.DOTALL)
            if match:
                section = match.group(1)
                items = re.split(r'[\n\-\•]', section)
                responsibilities = [item.strip() for item in items if item.strip() and len(item.strip()) > 10]
                if responsibilities:
                    break
        
        return responsibilities[:5]
    
    def _extract_experience_level(self, text: str) -> str:
        """Extract required experience level"""
        
        levels = ['entry level', 'junior', 'mid-level', 'mid level', 'senior', 'lead', 'principal', 'staff']
        years_patterns = [r'(\d+)\+?\s*years?']
        
        text_lower = text.lower()
        
        for level in levels:
            if level in text_lower:
                return level
        
        for pattern in years_patterns:
            match = re.search(pattern, text)
            if match:
                years = int(match.group(1))
                if years < 2:
                    return "entry level"
                elif years < 5:
                    return "mid-level"
                else:
                    return "senior"
        
        return "mid-level"
    
    def _extract_location(self, text: str) -> str:
        """Extract job location"""
        
        patterns = [
            r'location:?\s*([^\n,]+)',
            r'based in:\s*([^\n,]+)',
            r'located in:\s*([^\n,]+)',
        ]
        
        for pattern in patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                return match.group(1).strip()
        
        return "Remote"
    
    def _extract_employment_type(self, text: str) -> str:
        """Extract employment type"""
        
        types = ['full-time', 'part-time', 'contract', 'temporary', 'permanent', 'freelance']
        text_lower = text.lower()
        
        for emp_type in types:
            if emp_type in text_lower:
                return emp_type
        
        return "Full-time"
    
    def _detect_remote(self, text: str) -> bool:
        """Check if position offers remote work"""
        
        remote_keywords = ['remote', 'work from home', 'wfh', 'virtual', 'distributed']
        return any(kw in text.lower() for kw in remote_keywords)
    
    def _detect_relocation_required(self, text: str) -> bool:
        """Check if relocation is required"""
        
        relocation_keywords = ['relocation', 'willing to relocate', 'on-site']
        return any(kw in text.lower() for kw in relocation_keywords)
    
    def _extract_salary(self, text: str) -> str:
        """Extract salary range if available"""
        
        pattern = r'\$?([\d,]+)(?:\s*[-–]\s*\$?[\d,]+)?(?:\s*(?:per year|p/y|annual|yearly))?'
        match = re.search(pattern, text)
        
        if match:
            return match.group(0)
        
        return ""
    
    def _extract_deadline(self, text: str) -> Optional[datetime]:
        """Extract application deadline"""
        
        patterns = [
            r'deadline:?\s*([^\n]+)',
            r'apply by:?\s*([^\n]+)',
            r'closes?:?\s*([^\n]+)',
        ]
        
        for pattern in patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                date_str = match.group(1).strip()
                try:
                    # Try to parse date (this is simplified)
                    return datetime.strptime(date_str, '%Y-%m-%d')
                except:
                    pass
        
        return None
    
    def _extract_apply_email(self, text: str) -> str:
        """Extract email to send application to"""
        
        # Find emails in text
        email_pattern = r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b'
        matches = re.findall(email_pattern, text)
        
        if matches:
            # Prefer "apply" or "career" emails
            for email in matches:
                if 'apply' in email or 'career' in email or 'recruit' in email:
                    return email
            return matches[0]
        
        return ""
    
    def _extract_apply_contact_name(self, text: str) -> str:
        """Extract name of contact person for application"""
        
        patterns = [
            r'(?:contact|send to):?\s*([A-Z][a-z]+(?:\s+[A-Z][a-z]+)?)',
            r'(?:contact person|hiring manager|recruiter):?\s*([A-Z][a-z]+(?:\s+[A-Z][a-z]+)?)',
        ]
        
        for pattern in patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                return match.group(1).strip()
        
        return "Hiring Manager"
    
    def _extract_job_url(self, text: str) -> str:
        """Extract job posting URL if available"""
        
        url_pattern = r'https?://[^\s\n\)\"\']*'
        urls = re.findall(url_pattern, text)
        
        # Return first URL that looks like a job posting
        for url in urls:
            if any(job_kw in url.lower() for job_kw in ['job', 'career', 'position', 'apply']):
                return url
        
        return urls[0] if urls else ""
    
    def _calculate_extraction_confidence(self, job_data: Dict) -> float:
        """Calculate confidence score for extracted data"""
        
        confidence = 0.5  # Base score
        
        # Add points for required fields
        if job_data.get('job_title') and job_data['job_title'] != 'Software Position':
            confidence += 0.1
        
        if job_data.get('company_name') and job_data['company_name'] != 'Company':
            confidence += 0.1
        
        if job_data.get('job_description'):
            confidence += 0.1
        
        if job_data.get('required_skills'):
            confidence += 0.1
        
        if job_data.get('apply_email'):
            confidence += 0.1
        
        return min(1.0, confidence)


class EmailMonitor:
    """Monitor email inbox for job opportunities"""
    
    def __init__(self, email_service='gmail'):
        """
        Initialize email monitor
        
        Args:
            email_service: 'gmail' or 'imap'
        """
        self.email_service = email_service
        self.extractor = JobEmailExtractor()
        self.emails_processed = 0
        self.jobs_found = 0
    
    def fetch_emails(self, limit: int = 10) -> List[Tuple[str, str, str]]:
        """
        Fetch emails from inbox
        
        Returns:
            List of tuples: (message_id, subject, body)
        """
        # This will be implemented with specific provider integration
        pass
    
    def check_for_jobs(self, limit: int = 10) -> List[Dict]:
        """
        Check recent emails for job opportunities
        
        Returns:
            List of detected job opportunities
        """
        try:
            emails = self.fetch_emails(limit)
            job_opportunities = []
            
            for message_id, subject, body in emails:
                job_data = self.extractor.extract_from_text(body, subject)
                
                if job_data:
                    job_data['email_message_id'] = message_id
                    job_data['received_date'] = datetime.utcnow()
                    job_opportunities.append(job_data)
                    self.jobs_found += 1
                
                self.emails_processed += 1
            
            logger.info(f"Found {len(job_opportunities)} job opportunities")
            return job_opportunities
            
        except Exception as e:
            logger.error(f"Error checking for jobs: {e}")
            return []
