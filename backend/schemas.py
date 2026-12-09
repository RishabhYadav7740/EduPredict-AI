from datetime import date
from typing import Literal
from uuid import UUID
from pydantic import BaseModel, ConfigDict, Field

class Profile(BaseModel):
    model_config = ConfigDict(extra="forbid")
    Previous_Scores: float = Field(ge=0, le=100)
    Attendance: float = Field(ge=0, le=100)
    Hours_Studied: float = Field(ge=0, le=100)
    Sleep_Hours: float = Field(ge=0, le=24)
    Tutoring_Sessions: int = Field(ge=0, le=30)
    Extracurricular_Activities: Literal["Yes", "No"]

class PredictRequest(BaseModel):
    profile: Profile
    demo: bool = False
    student_id: UUID | None = None

class Scenario(BaseModel):
    baseline: Profile
    alternative: Profile
    target: float = Field(default=75, ge=0, le=100)
    save: bool = False
    demo: bool = False

class Plan(BaseModel):
    profile: Profile | None = None
    prediction_id: UUID | None = None
    target: float = Field(default=75, ge=0, le=100)

class PredictionResponse(BaseModel):
    id: str
    student_id: str | None
    student_number: int | None = None
    profile: Profile
    score: float
    category: str
    interval: list[float]
    baseline: float
    contributions: list[dict[str, str | float]]
    recommendations: list[dict[str, str]]
    warnings: list[str]
    version: str
    timestamp: str
    demo: bool

class Filters(BaseModel):
    search: str = Field(default="", max_length=40)
    category: str = Field(default="", max_length=40)
    start: date | None = None
    end: date | None = None
    min_attendance: float = Field(default=0, ge=0, le=100)
    max_attendance: float = Field(default=100, ge=0, le=100)
