"""
Resume Parsing Module
Extracts structured data from resumes in various formats
"""
import re
import json
from typing import Dict, List, Optional, Tuple
from pathlib import Path
import pdfplumber
from docx import Document
import logging

logger = logging.getLogger(__name__)


class ResumeParser:
    """Parse resume files and extract key information"""
    
    # Common section headers in resumes
    SECTION_HEADERS = {
        'experience': ['experience', 'professional experience', 'work experience', 'employment'],
        'skills': ['skills', 'technical skills', 'core competencies', 'competencies'],
        'education': ['education', 'educational background', 'academic'],
        'certifications': ['certifications', 'certificates', 'licenses', 'credentials'],
        'summary': ['summary', 'professional summary', 'objective', 'profile'],
    }
    
    # Technology keywords
    TECH_SKILLS = {
        'languages': ['python', 'java', 'c#', 'c++', 'javascript', 'typescript', 'vb.net', 
                     'php', 'ruby', 'golang', 'rust', 'scala', 'kotlin', 'swift'],
        'frameworks': ['.net', '.net core', '.net 8', 'asp.net', 'asp.net core', 'asp.net mvc',
                      'react', 'angular', 'vue.js', 'node.js', 'express', 'django', 'flask',
                      'spring', 'hibernate', 'entity framework', 'blazor', 'wpf'],
        'databases': ['sql server', 'postgresql', 'mysql', 'oracle', 'mongodb', 'cosmos db',
                     'dynamodb', 'redis', 'elasticsearch', 'cassandra', 'azure sql'],
        'cloud': ['azure', 'aws', 'google cloud', 'gcp', 'cloud', 'kubernetes', 'docker',
                 'app service', 'lambda', 'ec2', 'rds', 's3'],
        'devops': ['jenkins', 'gitlab', 'github', 'azure devops', 'ci/cd', 'docker',
                  'kubernetes', 'terraform', 'ansible', 'devops'],
        'tools': ['git', 'jira', 'visual studio', 'vs code', 'postman', 'swagger',
                 'splunk', 'datadog', 'newrelic'],
    }
    
    def __init__(self):
        self.extracted_data = {}
        
    def parse_file(self, file_path: str) -> Dict:
        """
        Parse resume file and extract all information
        
        Args:
            file_path: Path to resume file (PDF, DOCX, DOC, TXT)
            
        Returns:
            Dictionary with extracted resume data
        """
        file_path = Path(file_path)
        
        if not file_path.exists():
            raise FileNotFoundError(f"Resume file not found: {file_path}")
        
        file_ext = file_path.suffix.lower()
        
        try:
            if file_ext == '.pdf':
                text = self._extract_from_pdf(file_path)
            elif file_ext == '.docx':
                text = self._extract_from_docx(file_path)
            elif file_ext == '.doc':
                # Convert DOC to DOCX first or use alternative method
                text = self._extract_from_docx(file_path)
            elif file_ext == '.txt':
                text = self._extract_from_txt(file_path)
            else:
                raise ValueError(f"Unsupported file format: {file_ext}")
            
            return self._parse_text(text, file_path)
            
        except Exception as e:
            logger.error(f"Error parsing resume: {e}")
            return {
                "success": False,
                "error": str(e),
                "file_path": str(file_path)
            }
    
    def _extract_from_pdf(self, file_path: Path) -> str:
        """Extract text from PDF resume"""
        text = ""
        try:
            with pdfplumber.open(file_path) as pdf:
                for page in pdf.pages:
                    text += page.extract_text() or ""
        except Exception as e:
            logger.error(f"PDF extraction error: {e}")
            raise
        return text
    
    def _extract_from_docx(self, file_path: Path) -> str:
        """Extract text from DOCX resume"""
        try:
            doc = Document(file_path)
            text = ""
            for paragraph in doc.paragraphs:
                text += paragraph.text + "\n"
            for table in doc.tables:
                for row in table.rows:
                    for cell in row.cells:
                        text += cell.text + " "
            return text
        except Exception as e:
            logger.error(f"DOCX extraction error: {e}")
            raise
    
    def _extract_from_txt(self, file_path: Path) -> str:
        """Extract text from TXT resume"""
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                return f.read()
        except Exception as e:
            logger.error(f"TXT extraction error: {e}")
            raise
    
    def _parse_text(self, text: str, file_path: Path) -> Dict:
        """Parse extracted text and structure data"""
        
        # Clean text
        text = text.replace('\x00', '').strip()
        
        extracted = {
            "success": True,
            "file_path": str(file_path),
            "contact_info": self._extract_contact_info(text),
            "professional_summary": self._extract_section(text, 'summary'),
            "experience": self._extract_experience(text),
            "education": self._extract_education(text),
            "certifications": self._extract_certifications(text),
            "skills": self._extract_skills(text),
            "years_of_experience": self._calculate_years_of_experience(text),
        }
        
        return extracted
    
    def _extract_contact_info(self, text: str) -> Dict:
        """Extract contact information"""
        contact = {}
        
        # Email pattern
        email_pattern = r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b'
        email_match = re.search(email_pattern, text)
        if email_match:
            contact['email'] = email_match.group(0)
        
        # Phone pattern
        phone_pattern = r'\b(?:\d{1,3}[-.\s]?)?\(?(?:\d{3})\)?[-.\s]?(?:\d{3})[-.\s]?(?:\d{4})\b'
        phone_match = re.search(phone_pattern, text)
        if phone_match:
            contact['phone'] = phone_match.group(0)
        
        # Name (usually in first line)
        lines = text.split('\n')
        if lines:
            contact['name'] = lines[0].strip()
        
        # URL/LinkedIn
        url_pattern = r'https?://(?:www\.)?(?:linkedin\.com|github\.com|portfolio)[^\s]*'
        urls = re.findall(url_pattern, text, re.IGNORECASE)
        if urls:
            contact['urls'] = urls
        
        return contact
    
    def _extract_section(self, text: str, section_type: str) -> str:
        """Extract a specific section from resume text"""
        if section_type not in self.SECTION_HEADERS:
            return ""
        
        headers = self.SECTION_HEADERS[section_type]
        text_lower = text.lower()
        
        for header in headers:
            pattern = rf'\b{header}\b.*?(?=\b(?:' + '|'.join(
                h for headers_list in self.SECTION_HEADERS.values() 
                for h in headers_list if h != header
            ) + r')\b|$)'
            
            match = re.search(pattern, text_lower, re.IGNORECASE | re.DOTALL)
            if match:
                start = match.start()
                return text[start:match.end()].strip()
        
        return ""
    
    def _extract_experience(self, text: str) -> List[Dict]:
        """Extract work experience entries"""
        experience = []
        
        # Pattern: Company Name followed by job title and dates
        exp_pattern = r'(?P<company>[A-Z][A-Za-z\s&]*)\s*(?:\||-|,)?\s*(?P<title>[A-Za-z\s]*(?:Engineer|Developer|Manager|Analyst|Architect|Lead|Senior|Junior|Specialist|Consultant|Officer|Director|VP|President).*?)\s*(?P<dates>(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]*\s*\d{4}.*?)(?=\n|$)'
        
        matches = re.finditer(exp_pattern, text, re.MULTILINE | re.IGNORECASE)
        
        for match in matches:
            try:
                exp_entry = {
                    "company": match.group('company').strip(),
                    "title": match.group('title').strip(),
                    "dates": match.group('dates').strip(),
                }
                experience.append(exp_entry)
            except:
                continue
        
        return experience
    
    def _extract_education(self, text: str) -> List[Dict]:
        """Extract education entries"""
        education = []
        
        # Degree patterns
        degree_pattern = r'(?P<degree>(?:B\.?S\.?|B\.?A\.?|M\.?S\.?|M\.?B\.?A\.?|Ph\.?D\.?|B\.?Tech|M\.?Tech|Diploma|Associate)\.?)\s+(?:in|of)?\s+(?P<field>[A-Za-z\s]+?)(?:from|@|,|$)'
        
        matches = re.finditer(degree_pattern, text, re.IGNORECASE)
        
        for match in matches:
            try:
                edu_entry = {
                    "degree": match.group('degree').strip(),
                    "field": match.group('field').strip(),
                }
                education.append(edu_entry)
            except:
                continue
        
        return education
    
    def _extract_certifications(self, text: str) -> List[str]:
        """Extract certifications"""
        certifications = []
        
        cert_keywords = ['certification', 'certified', 'credential', 'license']
        lines = text.split('\n')
        
        capture = False
        for line in lines:
            line_lower = line.lower()
            
            if any(keyword in line_lower for keyword in cert_keywords):
                capture = True
            elif capture and line.strip():
                if any(header in line_lower for headers_list in self.SECTION_HEADERS.values() 
                       for header in headers_list):
                    capture = False
                else:
                    cert = line.strip()
                    if cert and len(cert) > 3:
                        certifications.append(cert)
        
        return certifications
    
    def _extract_skills(self, text: str) -> Dict[str, List[str]]:
        """Extract and categorize technical and soft skills"""
        skills = {
            'technical': [],
            'soft': [],
            'languages': [],
            'frameworks': [],
            'databases': [],
            'cloud': [],
            'devops': [],
            'tools': []
        }
        
        text_lower = text.lower()
        
        # Extract from TECH_SKILLS
        for category, skill_list in self.TECH_SKILLS.items():
            for skill in skill_list:
                if skill.lower() in text_lower:
                    skills[category].append(skill)
        
        # Soft skills
        soft_skills_list = ['leadership', 'communication', 'teamwork', 'problem solving',
                           'project management', 'analytical', 'critical thinking', 
                           'attention to detail', 'time management', 'adaptability']
        
        for skill in soft_skills_list:
            if skill.lower() in text_lower:
                skills['soft'].append(skill)
        
        return skills
    
    def _calculate_years_of_experience(self, text: str) -> int:
        """Estimate years of experience from resume"""
        
        # Look for date patterns
        date_pattern = r'\b((?:19|20)\d{2})\b'
        years = re.findall(date_pattern, text)
        
        if len(years) >= 2:
            years_int = [int(y) for y in years]
            earliest = min(years_int)
            return max(0, 2024 - earliest)  # Approximate
        
        # Look for "years" keyword
        exp_pattern = r'(\d+)\s*\+?\s*years?\s+(?:of\s+)?(?:professional\s+)?experience'
        match = re.search(exp_pattern, text, re.IGNORECASE)
        if match:
            return int(match.group(1))
        
        return 0


class ResumeToDict:
    """Convert parsed resume to structured dictionary for storage"""
    
    @staticmethod
    def convert(parsed_data: Dict) -> Dict:
        """Convert parsed resume data to structured format for database"""
        
        if not parsed_data.get('success', False):
            return parsed_data
        
        contact = parsed_data.get('contact_info', {})
        experience = parsed_data.get('experience', [])
        skills = parsed_data.get('skills', {})
        
        return {
            "full_name": contact.get('name', ''),
            "email": contact.get('email', ''),
            "phone": contact.get('phone', ''),
            "urls": contact.get('urls', []),
            "professional_summary": parsed_data.get('professional_summary', ''),
            
            "technical_skills": json.dumps(skills.get('technical', [])),
            "soft_skills": json.dumps(skills.get('soft', [])),
            "frameworks": json.dumps(skills.get('frameworks', [])),
            "databases": json.dumps(skills.get('databases', [])),
            "cloud_platforms": json.dumps(skills.get('cloud', [])),
            "devops_tools": json.dumps(skills.get('devops', [])),
            
            "companies": json.dumps([exp.get('company') for exp in experience if exp.get('company')]),
            "job_titles": json.dumps([exp.get('title') for exp in experience if exp.get('title')]),
            "experience_details": json.dumps(experience),
            "total_years_experience": parsed_data.get('years_of_experience', 0),
            
            "education": json.dumps(parsed_data.get('education', [])),
            "certifications": json.dumps(parsed_data.get('certifications', [])),
            
            "parsed_successfully": True,
        }
