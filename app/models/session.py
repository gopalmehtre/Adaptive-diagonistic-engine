from pydantic import BaseModel, Field, field_validator
from typing import List, Optional, Literal
from datetime import datetime


class AnswerRecord(BaseModel):
    question_id: str
    topic: str
    difficulty: float
    user_answer: str
    correct_answer: str
    is_correct: bool
    ability_after: float   # theta estimate after this response


class UserSession(BaseModel):
    """Tracks a student's adaptive test session."""
    id: Optional[str] = Field(None, alias="_id")
    student_id: str
    ability: float = 0.0          # IRT theta (latent trait), starts at 0 (≈ difficulty 0.5)
    questions_asked: List[str] = Field(default_factory=list)
    answers: List[AnswerRecord] = Field(default_factory=list)
    is_complete: bool = False
    study_plan: Optional[str] = None
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

    class Config:
        populate_by_name = True
        json_encoders = {datetime: lambda v: v.isoformat()}


class StartSessionRequest(BaseModel):
    student_id: str


class SubmitAnswerRequest(BaseModel):
    session_id: str
    question_id: str
    answer: Literal["A", "B", "C", "D"]

    @field_validator("answer", mode="before")
    @classmethod
    def normalize_answer(cls, value: str) -> str:
        return value.strip().upper() if isinstance(value, str) else value


class SessionSummary(BaseModel):
    session_id: str
    student_id: str
    ability: float
    total_questions: int
    correct: int
    accuracy: float
    topics_missed: List[str]
    is_complete: bool
    study_plan: Optional[str] = None
