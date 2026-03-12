from pydantic import BaseModel, Field
from typing import List, Optional
from bson import ObjectId


class QuestionModel(BaseModel):
    """MongoDB schema for GRE-style questions."""
    id: Optional[str] = Field(None, alias="_id")
    text: str
    options: List[str]           # e.g. ["A) ...", "B) ...", "C) ...", "D) ..."]
    correct_answer: str          # e.g. "A"
    difficulty: float            # 0.1 – 1.0  (IRT: b parameter)
    discrimination: float = 1.0  # IRT: a parameter (how well the item separates abilities)
    topic: str                   # e.g. "Algebra", "Vocabulary"
    tags: List[str] = Field(default_factory=list)

    class Config:
        populate_by_name = True
        arbitrary_types_allowed = True
        json_encoders = {ObjectId: str}


class QuestionOut(BaseModel):
    """Response model – never exposes correct_answer to the client."""
    id: str
    text: str
    options: List[str]
    difficulty: float
    topic: str
    tags: List[str]
