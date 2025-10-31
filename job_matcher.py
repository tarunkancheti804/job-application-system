"""
Job Matching Algorithm
Evaluates job opportunities against candidate resume using multiple scoring methods
"""
import json
import re
from typing import Dict, List, Tuple, Optional
from difflib import SequenceMatcher
from collections import Counter
import logging

logger = logging.getLogger(__name__)


class JobMatcher:
    """Match job opportunities to candidate resume"""
    
    def __init__(self, matching_config: Dict = None):
        """
        Initialize matcher with configuration
        
        Args:
            matching_config: Configuration dict with weights and thresholds
        """
        self.config = matching_config or {
            "skill_match_weight": 0.40,
            "experience_match_weight": 0.30,
            "role_alignment_weight": 0.30,
            "min_confidence_threshold": 0.70,
        }
    
    def match_job(self, resume_data: Dict, job_data: Dict) -> Dict:
        """
        Match a job opportunity against candidate resume
        
        Args:
            resume_data: Parsed resume dictionary
            job_data: Extracted job opportunity data
            
        Returns:
            Dictionary with match scores and analysis
        """
        
        try:
            # Extract key components
            resume_skills = self._get_resume_skills(resume_data)
            job_skills = self._parse_job_skills(job_data.get('required_skills', []))
            
            resume_experience = self._get_resume_experience(resume_data)
            job_experience_required = job_data.get('experience_level_required', '')
            
            job_title_target = job_data.get('job_title', '')
            resume_titles = resume_data.get('job_titles', [])
            
            # Calculate match scores
            skill_score = self._calculate_skill_match(resume_skills, job_skills)
            experience_score = self._calculate_experience_match(
                resume_experience, job_experience_required
            )
            role_score = self._calculate_role_alignment(resume_titles, job_title_target)
            
            # Weighted average
            total_score = (
                skill_score * self.config['skill_match_weight'] +
                experience_score * self.config['experience_match_weight'] +
                role_score * self.config['role_alignment_weight']
            )
            
            # Get confidence level
            confidence_level = self._get_confidence_level(total_score)
            
            # Generate explanation
            explanation = self._generate_explanation(
                skill_score, experience_score, role_score, total_score,
                resume_skills, job_skills
            )
            
            return {
                "match_successful": total_score >= self.config['min_confidence_threshold'],
                "confidence_score": round(total_score, 2),  # 0.0-1.0
                "confidence_level": confidence_level,
                "skill_match_percentage": round(skill_score * 100, 1),
                "experience_match_percentage": round(experience_score * 100, 1),
                "role_alignment_percentage": round(role_score * 100, 1),
                "explanation": explanation,
                "matched_skills": list(set(
                    [s for s in resume_skills if any(
                        self._similar(s, js, 0.7) for js in job_skills
                    )]
                )),
                "missing_skills": [
                    s for s in job_skills if not any(
                        self._similar(s, rs, 0.7) for rs in resume_skills
                    )
                ],
            }
            
        except Exception as e:
            logger.error(f"Error in job matching: {e}")
            return {
                "match_successful": False,
                "confidence_score": 0.0,
                "error": str(e)
            }
    
    def _get_resume_skills(self, resume_data: Dict) -> List[str]:
        """Extract all skills from resume"""
        skills = []
        
        # Get technical skills
        technical = resume_data.get('technical_skills', [])
        if isinstance(technical, str):
            technical = json.loads(technical)
        skills.extend(technical)
        
        # Get frameworks
        frameworks = resume_data.get('frameworks', [])
        if isinstance(frameworks, str):
            frameworks = json.loads(frameworks)
        skills.extend(frameworks)
        
        # Get databases
        databases = resume_data.get('databases', [])
        if isinstance(databases, str):
            databases = json.loads(databases)
        skills.extend(databases)
        
        # Get cloud
        cloud = resume_data.get('cloud_platforms', [])
        if isinstance(cloud, str):
            cloud = json.loads(cloud)
        skills.extend(cloud)
        
        # Get tools
        tools = resume_data.get('devops_tools', [])
        if isinstance(tools, str):
            tools = json.loads(tools)
        skills.extend(tools)
        
        return [s.lower().strip() for s in skills if s]
    
    def _parse_job_skills(self, required_skills: List) -> List[str]:
        """Parse required skills from job posting"""
        if isinstance(required_skills, str):
            if required_skills.startswith('['):
                required_skills = json.loads(required_skills)
            else:
                # Split by comma or newline
                required_skills = [s.strip() for s in required_skills.split(r'[,\n]')]
        
        return [s.lower().strip() for s in required_skills if s]
    
    def _calculate_skill_match(self, resume_skills: List[str], job_skills: List[str]) -> float:
        """
        Calculate skill match percentage
        
        Returns:
            0.0-1.0 score
        """
        if not job_skills:
            return 1.0  # No specific skills required
        
        if not resume_skills:
            return 0.0  # No skills but required
        
        matched = 0
        for job_skill in job_skills:
            for resume_skill in resume_skills:
                if self._similar(job_skill, resume_skill, threshold=0.7):
                    matched += 1
                    break
        
        return min(1.0, matched / len(job_skills))
    
    def _calculate_experience_match(self, resume_experience: int, job_experience: str) -> float:
        """
        Calculate experience level match
        
        Args:
            resume_experience: Years of experience from resume
            job_experience: Required experience level (e.g., "5+ years", "Senior", "Entry-level")
            
        Returns:
            0.0-1.0 score
        """
        # Parse required years from job posting
        required_years = self._parse_years_required(job_experience)
        
        if required_years == 0:
            return 1.0  # No specific requirement
        
        if resume_experience >= required_years:
            return 1.0
        elif resume_experience >= required_years * 0.8:
            return 0.8
        elif resume_experience >= required_years * 0.6:
            return 0.5
        else:
            return 0.2
    
    def _calculate_role_alignment(self, resume_titles: List[str], target_title: str) -> float:
        """
        Calculate how well resume titles align with target job title
        
        Returns:
            0.0-1.0 score
        """
        target_title = target_title.lower().strip()
        
        if not target_title:
            return 0.5
        
        if not resume_titles:
            return 0.0
        
        resume_titles = [t.lower().strip() for t in resume_titles if t]
        
        # Check for exact or similar titles
        for resume_title in resume_titles:
            similarity = self._similar(target_title, resume_title, threshold=0.0)
            if similarity > 0.7:
                return 1.0
            elif similarity > 0.5:
                return 0.8
        
        # Check for role category matches
        categories = {
            'developer': ['developer', 'engineer', 'programmer', 'coder'],
            'architect': ['architect', 'lead', 'principal', 'senior architect'],
            'manager': ['manager', 'lead', 'director', 'head'],
            'analyst': ['analyst', 'business analyst', 'data analyst'],
            'qa': ['qa', 'quality', 'tester', 'test'],
        }
        
        target_category = None
        for category, keywords in categories.items():
            if any(kw in target_title for kw in keywords):
                target_category = category
                break
        
        if target_category:
            for resume_title in resume_titles:
                if any(kw in resume_title for kw in categories[target_category]):
                    return 0.7
        
        return 0.4
    
    def _parse_years_required(self, experience_text: str) -> int:
        """Extract years required from text like '5+ years' or 'Senior'"""
        if not experience_text:
            return 0
        
        experience_text = experience_text.lower()
        
        # Look for numeric patterns
        match = re.search(r'(\d+)\+?\s*years?', experience_text)
        if match:
            return int(match.group(1))
        
        # Map seniority levels to years
        level_mapping = {
            'entry': 0,
            'junior': 1,
            'mid': 3,
            'senior': 5,
            'lead': 7,
            'principal': 10,
            'staff': 10,
        }
        
        for level, years in level_mapping.items():
            if level in experience_text:
                return years
        
        return 0
    
    def _similar(self, a: str, b: str, threshold: float = 0.6) -> bool:
        """
        Check if two strings are similar (fuzzy matching)
        
        Args:
            a: First string
            b: Second string
            threshold: Similarity threshold (0.0-1.0)
            
        Returns:
            True if similarity >= threshold
        """
        a = a.lower().strip()
        b = b.lower().strip()
        
        if a == b:
            return True
        
        # Check if one contains the other
        if len(a) > 3 and (a in b or b in a):
            return True
        
        # Levenshtein-based similarity
        ratio = SequenceMatcher(None, a, b).ratio()
        return ratio >= threshold
    
    def _get_confidence_level(self, score: float) -> str:
        """Map confidence score to level"""
        if score >= 0.80:
            return "HIGH"
        elif score >= 0.70:
            return "MEDIUM"
        else:
            return "LOW"
    
    def _generate_explanation(self, skill_score: float, exp_score: float, 
                            role_score: float, total_score: float,
                            resume_skills: List[str], job_skills: List[str]) -> str:
        """Generate human-readable explanation of match"""
        
        explanations = []
        
        if skill_score >= 0.8:
            explanations.append("Excellent skill match with strong overlap in required technologies")
        elif skill_score >= 0.6:
            explanations.append("Good skill match with most required technologies present")
        elif skill_score >= 0.4:
            explanations.append("Moderate skill match; some required skills are missing")
        else:
            explanations.append("Limited skill match; many required skills are missing")
        
        if exp_score >= 0.9:
            explanations.append("Experience level exceeds or meets requirements")
        elif exp_score >= 0.6:
            explanations.append("Experience level is close to requirements")
        else:
            explanations.append("Experience level may be below requirements")
        
        if role_score >= 0.7:
            explanations.append("Relevant role background and experience")
        elif role_score >= 0.4:
            explanations.append("Related but not identical role background")
        else:
            explanations.append("Different role background; may require transition")
        
        return " | ".join(explanations)


class BatchMatcher:
    """Match multiple jobs in batch"""
    
    def __init__(self, matcher: JobMatcher):
        self.matcher = matcher
    
    def match_jobs(self, resume_data: Dict, job_opportunities: List[Dict], 
                   threshold: float = 0.70) -> List[Dict]:
        """
        Match multiple jobs and return ranked results
        
        Returns:
            List of matches sorted by confidence score (descending)
        """
        matches = []
        
        for job in job_opportunities:
            match = self.matcher.match_job(resume_data, job)
            
            if match.get('match_successful'):
                match['job_title'] = job.get('job_title')
                match['company_name'] = job.get('company_name')
                match['job_id'] = job.get('id')
                matches.append(match)
        
        # Sort by confidence score
        matches.sort(key=lambda x: x.get('confidence_score', 0), reverse=True)
        
        return matches
