"""
Application Generation & Email Sending Module
Generates personalized cover letters and sends applications
"""
import json
from typing import Dict, Optional, Tuple
from datetime import datetime
import smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.base import MIMEBase
from email.mime.text import MIMEText
from email.utils import formatdate
from email import encoders
import logging

logger = logging.getLogger(__name__)


class CoverLetterGenerator:
    """Generate personalized cover letters using templates or LLM"""
    
    # Professional cover letter template
    TEMPLATE = """Dear {hiring_manager_name},

I am writing to express my strong interest in the {job_title} position at {company_name}. With my {years_experience} years of professional experience as a {current_role} and proven expertise in {key_skills}, I am confident that I can make significant contributions to your team.

In my current role at {current_company}, I have successfully {key_achievement}. My technical expertise includes {technical_skills}, which directly aligns with the requirements outlined in your job posting. I have consistently demonstrated my ability to {relevant_responsibility}.

Beyond my technical skills, I bring strong {soft_skills} abilities that enable me to work effectively with cross-functional teams and deliver results in fast-paced environments. I am particularly interested in {company_interest_reason} and am excited about the opportunity to contribute to {company_mission_or_values}.

I am confident that my background, skills, and passion make me an ideal candidate for this role. I would welcome the opportunity to discuss how my experience and capabilities can benefit {company_name}. Thank you for considering my application. I look forward to the possibility of speaking with you soon.

Best regards,
{candidate_name}
{candidate_phone}
{candidate_email}
"""
    
    def __init__(self, use_llm: bool = False, llm_client=None):
        """
        Initialize cover letter generator
        
        Args:
            use_llm: Whether to use LLM for generation (requires llm_client)
            llm_client: LLM client instance (Anthropic, OpenAI, etc.)
        """
        self.use_llm = use_llm
        self.llm_client = llm_client
    
    def generate(self, resume_data: Dict, job_data: Dict, match_data: Dict) -> str:
        """
        Generate personalized cover letter
        
        Args:
            resume_data: Parsed resume data
            job_data: Job opportunity data
            match_data: Job matching results
            
        Returns:
            Personalized cover letter text
        """
        
        if self.use_llm and self.llm_client:
            return self._generate_with_llm(resume_data, job_data, match_data)
        else:
            return self._generate_from_template(resume_data, job_data, match_data)
    
    def _generate_from_template(self, resume_data: Dict, job_data: Dict, 
                               match_data: Dict) -> str:
        """Generate cover letter from template"""
        
        try:
            # Extract data
            contact_info = resume_data.get('contact_info', {})
            experience = resume_data.get('experience', [])
            
            # Get current role
            current_role = "Software Professional"
            current_company = "Previous Organization"
            if experience:
                current_role = experience[0].get('title', 'Software Professional')
                current_company = experience[0].get('company', 'Previous Organization')
            
            # Get years of experience
            years_exp = resume_data.get('years_of_experience', 5)
            
            # Get skills
            skills_dict = resume_data.get('skills', {})
            technical_skills = skills_dict.get('technical', [])[:3]
            soft_skills = skills_dict.get('soft', [])[:2]
            
            # Format data
            replacements = {
                '{hiring_manager_name}': "Hiring Manager",
                '{job_title}': job_data.get('job_title', 'Position'),
                '{company_name}': job_data.get('company_name', 'Your Organization'),
                '{years_experience}': str(years_exp),
                '{current_role}': current_role,
                '{current_company}': current_company,
                '{key_skills}': ', '.join(technical_skills) if technical_skills else 'software development',
                '{key_achievement}': 'delivered high-quality solutions that meet business requirements',
                '{technical_skills}': ', '.join(technical_skills) if technical_skills else 'modern development technologies',
                '{relevant_responsibility}': 'design, develop, and maintain robust applications',
                '{soft_skills}': ', '.join(soft_skills) if soft_skills else 'communication and teamwork',
                '{company_interest_reason}': f"the {job_data.get('company_name', 'company')}'s innovative approach",
                '{company_mission_or_values}': "your team's success",
                '{candidate_name}': contact_info.get('name', 'Candidate'),
                '{candidate_phone}': contact_info.get('phone', ''),
                '{candidate_email}': contact_info.get('email', ''),
            }
            
            letter = self.TEMPLATE
            for placeholder, value in replacements.items():
                letter = letter.replace(placeholder, value)
            
            return letter
            
        except Exception as e:
            logger.error(f"Error generating cover letter from template: {e}")
            return self._generate_generic_cover_letter(resume_data, job_data)
    
    def _generate_with_llm(self, resume_data: Dict, job_data: Dict, 
                          match_data: Dict) -> str:
        """Generate cover letter using LLM"""
        
        try:
            prompt = f"""
Generate a professional, personalized cover letter for this job application:

Candidate Information:
- Name: {resume_data.get('contact_info', {}).get('name', 'Candidate')}
- Years of Experience: {resume_data.get('years_of_experience', 0)}
- Current Role: {resume_data.get('experience', [{}])[0].get('title', 'Software Professional')}
- Key Skills: {', '.join(resume_data.get('technical_skills', [])[:5])}
- Professional Summary: {resume_data.get('professional_summary', '')}

Job Information:
- Job Title: {job_data.get('job_title', 'Position')}
- Company: {job_data.get('company_name', 'Organization')}
- Description: {job_data.get('job_description', '')[:500]}
- Required Skills: {', '.join(job_data.get('required_skills', [])[:5])}
- Match Explanation: {match_data.get('explanation', '')}

Generate a 3-4 paragraph cover letter that:
1. Opens with interest in the specific role and company
2. Highlights relevant experience and skills from the candidate's resume
3. Explains why they're interested in this specific role and company
4. Closes with a professional call-to-action

Make it personal, specific to the job posting, and professional in tone.
"""
            
            if self.llm_client.__class__.__name__ == 'Anthropic':
                message = self.llm_client.messages.create(
                    model="claude-3-sonnet-20240229",
                    max_tokens=1000,
                    messages=[{"role": "user", "content": prompt}]
                )
                return message.content[0].text
            else:
                # OpenAI or other provider
                response = self.llm_client.ChatCompletion.create(
                    model="gpt-4",
                    messages=[{"role": "user", "content": prompt}],
                    temperature=0.7,
                    max_tokens=1000
                )
                return response['choices'][0]['message']['content']
            
        except Exception as e:
            logger.error(f"Error generating cover letter with LLM: {e}")
            return self._generate_generic_cover_letter(resume_data, job_data)
    
    def _generate_generic_cover_letter(self, resume_data: Dict, job_data: Dict) -> str:
        """Generate basic cover letter as fallback"""
        
        contact = resume_data.get('contact_info', {})
        
        return f"""Dear Hiring Manager,

I am interested in the {job_data.get('job_title', 'position')} role at {job_data.get('company_name', 'your organization')}. 

With my {resume_data.get('years_of_experience', 'several')} years of experience in software development and a strong background in the technologies listed in your job posting, I believe I am well-qualified for this opportunity.

I would appreciate the opportunity to discuss how my skills and experience can contribute to your team. Thank you for considering my application.

Best regards,
{contact.get('name', 'Candidate')}
{contact.get('email', '')}
{contact.get('phone', '')}
"""


class EmailSender:
    """Handle email sending for applications"""
    
    def __init__(self, smtp_config: Dict):
        """
        Initialize email sender
        
        Args:
            smtp_config: SMTP configuration with host, port, username, password
        """
        self.smtp_host = smtp_config.get('host', 'smtp.gmail.com')
        self.smtp_port = smtp_config.get('port', 587)
        self.sender_email = smtp_config.get('username')
        self.sender_password = smtp_config.get('password')
        self.sender_name = smtp_config.get('sender_name', 'Candidate')
    
    def send_application(self, recipient_email: str, recipient_name: str,
                        subject: str, body: str, 
                        resume_path: Optional[str] = None,
                        rate_limit: int = 5) -> Tuple[bool, str]:
        """
        Send application email with optional resume attachment
        
        Args:
            recipient_email: Email address to send to
            recipient_name: Name of recipient (for greeting)
            subject: Email subject
            body: Email body (cover letter)
            resume_path: Path to resume file to attach
            rate_limit: Seconds to wait between sends
            
        Returns:
            Tuple of (success: bool, message: str)
        """
        
        try:
            import time
            
            # Create message
            message = MIMEMultipart('alternative')
            message['Subject'] = subject
            message['From'] = f"{self.sender_name} <{self.sender_email}>"
            message['To'] = recipient_email
            message['Date'] = formatdate(localtime=True)
            message['Message-ID'] = self._generate_message_id()
            
            # Attach body
            message.attach(MIMEText(body, 'plain'))
            
            # Attach resume if provided
            if resume_path:
                try:
                    with open(resume_path, 'rb') as attachment:
                        part = MIMEBase('application', 'octet-stream')
                        part.set_payload(attachment.read())
                        encoders.encode_base64(part)
                        part.add_header(
                            'Content-Disposition',
                            f'attachment; filename= {resume_path.split("/")[-1]}'
                        )
                        message.attach(part)
                except Exception as e:
                    logger.warning(f"Could not attach resume: {e}")
            
            # Send email
            try:
                server = smtplib.SMTP(self.smtp_host, self.smtp_port)
                server.starttls()
                server.login(self.sender_email, self.sender_password)
                server.send_message(message)
                server.quit()
                
                logger.info(f"Email sent successfully to {recipient_email}")
                return True, "Email sent successfully"
                
            except smtplib.SMTPAuthenticationError:
                return False, "Authentication failed. Check email and password."
            except smtplib.SMTPException as e:
                return False, f"SMTP error: {str(e)}"
            
            # Rate limiting
            time.sleep(rate_limit)
            
        except Exception as e:
            logger.error(f"Error sending email: {e}")
            return False, f"Error sending email: {str(e)}"
    
    def _generate_message_id(self) -> str:
        """Generate unique Message-ID"""
        from email.utils import make_msgid
        return make_msgid()
    
    def send_batch(self, applications: list, rate_limit: int = 5) -> Dict:
        """
        Send multiple applications with rate limiting
        
        Args:
            applications: List of dicts with recipient, subject, body, resume_path
            rate_limit: Seconds to wait between sends
            
        Returns:
            Summary of send results
        """
        results = {
            "total": len(applications),
            "successful": 0,
            "failed": 0,
            "errors": []
        }
        
        for app in applications:
            success, message = self.send_application(
                recipient_email=app.get('recipient_email'),
                recipient_name=app.get('recipient_name'),
                subject=app.get('subject'),
                body=app.get('body'),
                resume_path=app.get('resume_path'),
                rate_limit=rate_limit
            )
            
            if success:
                results["successful"] += 1
            else:
                results["failed"] += 1
                results["errors"].append({
                    "recipient": app.get('recipient_email'),
                    "error": message
                })
        
        return results


class ApplicationManager:
    """Manage the complete application workflow"""
    
    def __init__(self, llm_client=None, smtp_config: Dict = None):
        self.cover_letter_gen = CoverLetterGenerator(
            use_llm=llm_client is not None,
            llm_client=llm_client
        )
        self.email_sender = EmailSender(smtp_config or {})
    
    def prepare_application(self, resume_data: Dict, job_data: Dict, 
                           match_data: Dict, resume_file_path: str) -> Dict:
        """
        Prepare complete application package
        
        Returns:
            Dictionary with cover letter, email details, and metadata
        """
        
        cover_letter = self.cover_letter_gen.generate(
            resume_data, job_data, match_data
        )
        
        subject = f"Application for {job_data.get('job_title')} at {job_data.get('company_name')}"
        
        return {
            "cover_letter": cover_letter,
            "subject": subject,
            "recipient_email": job_data.get('apply_email'),
            "recipient_name": job_data.get('apply_name', 'Hiring Manager'),
            "resume_path": resume_file_path,
            "job_data": job_data,
            "match_score": match_data.get('confidence_score'),
            "prepared_at": datetime.utcnow().isoformat()
        }
    
    def send_application(self, application: Dict) -> Tuple[bool, str]:
        """Send prepared application"""
        
        return self.email_sender.send_application(
            recipient_email=application.get('recipient_email'),
            recipient_name=application.get('recipient_name'),
            subject=application.get('subject'),
            body=application.get('cover_letter'),
            resume_path=application.get('resume_path')
        )
