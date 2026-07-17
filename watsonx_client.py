"""
watsonx_client.py — IBM watsonx.ai Granite 4-H-Small Chat Client
AI Career Guidance Application
"""
import logging
from typing import Optional
from ibm_watsonx_ai import Credentials
from ibm_watsonx_ai.foundation_models import ModelInference
from config import config

logger = logging.getLogger(__name__)

# ------------------------------------------------------------------ #
#  System personas                                                     #
# ------------------------------------------------------------------ #
CAREER_ADVISOR_SYSTEM = (
    "You are an expert AI career guidance counselor with 20+ years of experience in career development, "
    "talent assessment, and workforce planning across technology, business, healthcare, engineering, and creative fields. "
    "You provide structured, personalized, data-driven career advice based on a user's specific profile. "
    "Always format your responses clearly with numbered sections, bullet points, and actionable steps. "
    "Be encouraging, realistic, and specific — avoid generic advice."
)

SKILL_ANALYST_SYSTEM = (
    "You are a senior skills analyst and learning development expert with deep knowledge of job market trends, "
    "in-demand technical and soft skills, and professional certifications. "
    "You identify skill gaps precisely and recommend targeted, realistic learning resources."
)

ROADMAP_SYSTEM = (
    "You are a professional career coach and learning roadmap designer. "
    "You create detailed, actionable, time-bound learning and career development plans. "
    "Structure your roadmaps with clear phases, milestones, specific resources (course names, platforms, certifications), "
    "and measurable outcomes. Be specific and realistic about timelines."
)


class WatsonxCareerClient:
    """Singleton IBM watsonx.ai Granite client for career guidance."""

    def __init__(self):
        self._model: Optional[ModelInference] = None
        self._initialized = False

    def _init_model(self) -> None:
        if self._initialized:
            return
        try:
            creds = Credentials(url=config.IBM_ENDPOINT, api_key=config.IBM_API_KEY)
            self._model = ModelInference(
                model_id=config.IBM_MODEL_ID,
                credentials=creds,
                project_id=config.IBM_PROJECT_ID,
            )
            self._initialized = True
            logger.info("WatsonxCareerClient ready — model: %s", config.IBM_MODEL_ID)
        except Exception as exc:
            logger.error("Init failed: %s", exc)
            raise RuntimeError(f"WatsonxClient init failed: {exc}") from exc

    def _chat(self, system: str, user: str, max_tokens: int = None) -> str:
        self._init_model()
        params = {
            "max_tokens": max_tokens or config.MAX_TOKENS,
            "temperature": config.TEMPERATURE,
            "top_p": config.TOP_P,
        }
        try:
            resp = self._model.chat(
                messages=[
                    {"role": "system", "content": system},
                    {"role": "user",   "content": user},
                ],
                params=params,
            )
            return resp["choices"][0]["message"]["content"].strip()
        except Exception as exc:
            logger.error("Chat error: %s", exc)
            raise RuntimeError(f"LLM generation failed: {exc}") from exc

    # ------------------------------------------------------------------ #
    #  1. Career Path Recommendations                                      #
    # ------------------------------------------------------------------ #
    def generate_career_paths(self, profile: dict) -> str:
        user = f"""Based on the following user profile, provide a comprehensive career guidance report.

USER PROFILE:
- Name: {profile.get('name', 'User')}
- Education: {profile.get('education', 'Not specified')}
- Field of Study: {profile.get('field_of_study', 'Not specified')}
- Years of Experience: {profile.get('experience_years', '0')} years
- Current Role: {profile.get('current_role', 'Student / Entry level')}
- Technical Skills: {', '.join(profile.get('tech_skills', [])) or 'Not specified'}
- Soft Skills: {', '.join(profile.get('soft_skills', [])) or 'Not specified'}
- Interests & Passions: {profile.get('interests', 'Not specified')}
- Career Goals: {profile.get('career_goals', 'Not specified')}
- Preferred Work Style: {profile.get('work_style', 'Not specified')}
- Location / Remote Preference: {profile.get('location_pref', 'Flexible')}

Please provide:

1. CAREER PATH RECOMMENDATIONS (Top 3, ranked by fit)
   For each path:
   - Career Path Title
   - Why it fits this profile (3 specific reasons)
   - Target Job Roles (list 4-5 specific job titles)
   - Industry Domains (list 3-4 industries)
   - Average Salary Range
   - Growth Outlook (next 5 years)

2. STRENGTHS ANALYSIS
   - Top 5 strengths inferred from the profile
   - How each strength translates to career advantage

3. AREAS FOR IMPROVEMENT
   - Key gaps identified
   - Why addressing these will unlock opportunities"""
        return self._chat(CAREER_ADVISOR_SYSTEM, user, max_tokens=2000)

    # ------------------------------------------------------------------ #
    #  2. Skill Gap Analysis                                               #
    # ------------------------------------------------------------------ #
    def generate_skill_gap_analysis(self, profile: dict, target_role: str) -> str:
        user = f"""Perform a detailed skill gap analysis for this user targeting the role: "{target_role}"

USER PROFILE:
- Education: {profile.get('education', 'Not specified')}
- Field of Study: {profile.get('field_of_study', 'Not specified')}
- Current Technical Skills: {', '.join(profile.get('tech_skills', [])) or 'None listed'}
- Current Soft Skills: {', '.join(profile.get('soft_skills', [])) or 'None listed'}
- Experience: {profile.get('experience_years', '0')} years as {profile.get('current_role', 'student')}
- Interests: {profile.get('interests', 'Not specified')}

TARGET ROLE: {target_role}

Provide:

1. REQUIRED SKILLS FOR {target_role.upper()}
   - Must-have Technical Skills (list 8-10 with proficiency level needed)
   - Must-have Soft Skills (list 5-6)
   - Nice-to-have Skills (list 4-5)

2. CURRENT SKILL ASSESSMENT
   - Skills they ALREADY HAVE that are relevant (rate match: Strong / Partial / Weak)
   - Skills they are MISSING (critical gaps)
   - Skills that are TRANSFERABLE from their background

3. GAP PRIORITY MATRIX
   Rank the top 6 gaps by: Priority (High/Medium/Low) | Effort to Learn | Impact on Employability

4. SKILL DEVELOPMENT RECOMMENDATIONS
   For each critical gap, recommend:
   - Specific resource (course name + platform)
   - Estimated time to competency
   - How to demonstrate this skill (project / certification)"""
        return self._chat(SKILL_ANALYST_SYSTEM, user, max_tokens=2000)

    # ------------------------------------------------------------------ #
    #  3. Learning Roadmap                                                 #
    # ------------------------------------------------------------------ #
    def generate_learning_roadmap(self, profile: dict, target_role: str) -> str:
        user = f"""Create a detailed learning roadmap for this user to become a {target_role}.

USER PROFILE:
- Education: {profile.get('education', 'Not specified')} in {profile.get('field_of_study', 'Not specified')}
- Experience: {profile.get('experience_years', '0')} years
- Current Skills: {', '.join(profile.get('tech_skills', [])) or 'Beginner'}
- Available Time: {profile.get('weekly_hours', '10')} hours/week
- Learning Style: {profile.get('learning_style', 'Mixed')}

TARGET ROLE: {target_role}

Create a structured roadmap:

PHASE 1 — FOUNDATION (Months 1-2)
- Topics to cover
- Recommended courses (name + platform + link hint)
- Projects to build
- Milestone: what you should be able to do

PHASE 2 — CORE SKILLS (Months 3-5)
- Topics to cover
- Recommended courses
- Portfolio projects (describe 2 specific project ideas)
- Certifications to pursue
- Milestone

PHASE 3 — SPECIALIZATION & JOB READINESS (Months 6-8)
- Advanced topics
- Industry certifications (name + issuing body)
- Portfolio capstone project idea
- Networking & community involvement
- Milestone: job-ready checklist

SHORT-TERM ACTION PLAN (Next 3-6 months)
- Week 1-2: Immediate actions
- Month 1: Key goals
- Month 3: Progress checkpoint
- Month 6: Target outcome

MEDIUM-TERM ACTION PLAN (6-24 months)
- Career milestones
- Salary progression expectations
- Leadership / specialization paths"""
        return self._chat(ROADMAP_SYSTEM, user, max_tokens=2000)

    # ------------------------------------------------------------------ #
    #  4. Full Guidance Report (all-in-one)                               #
    # ------------------------------------------------------------------ #
    def generate_full_report(self, profile: dict) -> str:
        user = f"""Generate a comprehensive AI Career Guidance Report for this user.

USER PROFILE:
- Name: {profile.get('name', 'User')}
- Age: {profile.get('age', 'Not specified')}
- Education: {profile.get('education', 'Not specified')} in {profile.get('field_of_study', 'Not specified')}
- Years of Experience: {profile.get('experience_years', '0')} years
- Current Role: {profile.get('current_role', 'Student')}
- Technical Skills: {', '.join(profile.get('tech_skills', [])) or 'Not specified'}
- Soft Skills: {', '.join(profile.get('soft_skills', [])) or 'Not specified'}
- Interests: {profile.get('interests', 'Not specified')}
- Career Goals: {profile.get('career_goals', 'Not specified')}
- Preferred Work Style: {profile.get('work_style', 'Not specified')}
- Available Learning Hours/Week: {profile.get('weekly_hours', '10')}

Generate a full structured report with these sections:

## EXECUTIVE SUMMARY
2-3 sentences capturing the user's profile and primary recommendation.

## TOP 3 CAREER PATH RECOMMENDATIONS
For each: title, fit score (X/10), key reasons, top 3 job titles, salary range, 5-year outlook.

## STRENGTHS ASSESSMENT
5 key strengths with career application for each.

## SKILL GAP ANALYSIS
For the #1 recommended career path: critical missing skills, priority level, time to learn.

## PERSONALIZED LEARNING ROADMAP
3-phase plan (Foundation → Core Skills → Job Readiness) with specific courses and projects.

## ACTION PLAN
- Immediate (This Week): 3 specific actions
- Short-term (3-6 months): 5 measurable goals
- Medium-term (1-2 years): 3 career milestones

## INDUSTRY INSIGHTS
Trends and opportunities relevant to the recommended career paths.

Keep the report detailed, specific to this profile, and actionable. Avoid generic advice."""
        return self._chat(CAREER_ADVISOR_SYSTEM, user, max_tokens=2500)

    # ------------------------------------------------------------------ #
    #  5. Interview Preparation Tips                                       #
    # ------------------------------------------------------------------ #
    def generate_interview_prep(self, profile: dict, target_role: str) -> str:
        user = f"""Provide targeted interview preparation for: {target_role}

Candidate Profile:
- Background: {profile.get('education', '')} in {profile.get('field_of_study', '')}
- Experience: {profile.get('experience_years', '0')} years, current role: {profile.get('current_role', 'student')}
- Skills: {', '.join(profile.get('tech_skills', [])) or 'entry-level'}

Provide:

1. TOP 10 LIKELY INTERVIEW QUESTIONS
   For each: the question + a strong answer strategy (2-3 sentences)

2. TECHNICAL ASSESSMENT TOPICS
   List 8 key topics likely to be tested with suggested preparation resources

3. PORTFOLIO / PROJECTS TO SHOWCASE
   Recommend 3 specific project types that would impress interviewers for {target_role}

4. SALARY NEGOTIATION TIPS
   Market range for this role + 5 negotiation tactics

5. PRE-INTERVIEW CHECKLIST
   10 things to do in the week before an interview for this role"""
        return self._chat(CAREER_ADVISOR_SYSTEM, user, max_tokens=1800)


# Module-level singleton
granite = WatsonxCareerClient()
