import uuid
from datetime import datetime, timezone
from pydantic import Field, UUID4, BaseModel
from typing import List, Literal, Optional, Dict, Any, Union

class FeedbackPayload(BaseModel):
    name: str = "Anonymous"
    feedback: str

class AuthRequest(BaseModel):
    email: str
    password: str

class Interview(BaseModel):
    id: UUID4 = Field(default_factory=uuid.uuid4) 
    job_description: Optional[str] = None
    duration: Optional[int] = None
    status: Literal["active", "completed", "failed"] = "active"
    created_at: datetime
    completed_at: Optional[datetime] = None
    messages: List[Dict[str, Any]] = []
    job_requirements: Optional[Dict[str, Any]] = None
    resume_text: Optional[str] = None
    evaluation_score: Optional[str] = None
    evaluation_details: Optional[Dict[str, Any]] = None


class SetupInterviewRequest(BaseModel):
    interview_id: Optional[str] = None
    job_description: str
    resume_base64: str
    duration: int

class SetupInterviewResponse(BaseModel):
    interview_id: str
    status: str

class EvaluateRequest(BaseModel):
    interview_id: str

class Users(BaseModel):
    id: UUID4 = Field(default_factory=uuid.uuid4)
    email: str
    password: str
    created_at: datetime
    updated_at: datetime

class JDAnalysis(BaseModel):
    must_have_requirements: Dict[str, Any]
    good_to_have_requirements: Dict[str, Any]
    additional_screening_criteria: Union[List[str], Dict[str, Any]]

class ResumeAnalysis(BaseModel):
    requirement_match: JDAnalysis
    qualitative_assessment: Dict[str, Any]
    final_recommendation: str
    summary_of_key_factors: List[str]
