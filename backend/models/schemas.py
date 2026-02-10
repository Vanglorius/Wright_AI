from pydantic import BaseModel, EmailStr, Field
from typing import Optional, Any
from uuid import UUID
from datetime import datetime


# ─── Auth ────────────────────────────────────────────────────────────────────

class UserCreate(BaseModel):
    email: str
    password: str
    full_name: Optional[str] = None


class UserLogin(BaseModel):
    email: str
    password: str


class UserResponse(BaseModel):
    id: UUID
    email: str
    full_name: Optional[str]
    subscription_tier: str
    analyses_used_this_month: int
    created_at: datetime

    class Config:
        from_attributes = True


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"


# ─── Resume ──────────────────────────────────────────────────────────────────

class ResumeResponse(BaseModel):
    id: UUID
    name: Optional[str]
    original_filename: Optional[str]
    created_at: datetime

    class Config:
        from_attributes = True


# ─── Analysis ────────────────────────────────────────────────────────────────

class AnalysisRequest(BaseModel):
    resume_id: Optional[UUID] = None
    job_posting_text: Optional[str] = None
    job_posting_url: Optional[str] = None
    company_name: Optional[str] = None
    job_title: Optional[str] = None


class AnalysisJobResponse(BaseModel):
    id: UUID
    status: str
    current_module: int
    progress_pct: float
    company_name: Optional[str]
    job_title: Optional[str]
    error_message: Optional[str]
    created_at: datetime
    completed_at: Optional[datetime]

    class Config:
        from_attributes = True


class AnalysisReportResponse(BaseModel):
    id: UUID
    status: str
    company_name: Optional[str]
    job_title: Optional[str]
    module_results: Optional[dict]
    created_at: datetime
    completed_at: Optional[datetime]

    class Config:
        from_attributes = True


# ─── Module Outputs ──────────────────────────────────────────────────────────

class FitScore(BaseModel):
    overall: int
    hard_skills: int
    soft_skills: int
    experience_level: int
    education: int
    keyword_overlap: int


class KeywordGaps(BaseModel):
    critical: list[str] = []
    important: list[str] = []
    nice_to_have: list[str] = []


class FitAnalysisOutput(BaseModel):
    module: str = "fit_analysis"
    summary: str
    fit_score: FitScore
    keyword_gaps: KeywordGaps
    strengths: list[str] = []
    red_flags: list[str] = []
    transferable_skills: list[str] = []
    hidden_requirements: list[str] = []
    experience_assessment: str = ""
    confidence: float = 0.0


class ChangeDetail(BaseModel):
    original: str
    optimized: str
    reason: str


class ATSOptimizationOutput(BaseModel):
    module: str = "ats_optimization"
    summary: str
    optimized_resume_text: str
    changes_made: list[ChangeDetail] = []
    formatting_issues: list[str] = []
    new_ats_score: int = 0
    skills_section_reorder: list[str] = []
    summary_rewrite: str = ""
    confidence: float = 0.0


class CompanyIntelOutput(BaseModel):
    module: str = "company_intel"
    summary: str
    company_overview: str = ""
    culture_signals: list[str] = []
    recent_news: list[str] = []
    competitors: list[str] = []
    likely_team_structure: str = ""
    interview_culture: str = ""
    insider_talking_points: list[str] = []
    confidence: float = 0.0


class InterviewQuestion(BaseModel):
    question: str
    category: str  # behavioral, technical, situational, red_flag
    probability: str = "medium"  # high, medium, low
    suggested_answer: str = ""
    star_framework: Optional[dict] = None


class STARStory(BaseModel):
    title: str
    situation: str
    task: str
    action: str
    result: str
    applicable_questions: list[str] = []


class InterviewPrepOutput(BaseModel):
    module: str = "interview_prep"
    summary: str
    behavioral_questions: list[InterviewQuestion] = []
    technical_questions: list[InterviewQuestion] = []
    situational_questions: list[InterviewQuestion] = []
    red_flag_questions: list[InterviewQuestion] = []
    star_story_bank: list[STARStory] = []
    questions_to_ask: list[str] = []
    delivery_tips: list[str] = []
    confidence: float = 0.0


class CoverLetterOutput(BaseModel):
    module: str = "cover_letter"
    summary: str
    formal_version: str = ""
    conversational_version: str = ""
    word_count: int = 0
    confidence: float = 0.0


class NegotiationScript(BaseModel):
    scenario: str
    script: str
    psychology: str = ""


class SalaryNegotiationOutput(BaseModel):
    module: str = "salary_negotiation"
    summary: str
    salary_range: dict = {}  # {floor, midpoint, ceiling, confidence}
    candidate_target: str = ""
    negotiation_scripts: list[NegotiationScript] = []
    total_comp_breakdown: list[str] = []
    timing_strategy: str = ""
    walk_away_analysis: str = ""
    confidence: float = 0.0


class ApplicationStrategyOutput(BaseModel):
    module: str = "application_strategy"
    summary: str
    priority_score: int = 0
    submission_checklist: list[str] = []
    networking_strategy: str = ""
    linkedin_outreach_templates: list[str] = []
    follow_up_timeline: list[dict] = []
    parallel_applications: list[str] = []
    plan_b: str = ""
    elevator_pitch: str = ""
    confidence: float = 0.0
