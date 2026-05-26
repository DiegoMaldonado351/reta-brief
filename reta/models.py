from enum import Enum
from typing import List

from pydantic import BaseModel, Field


class Confidence(str, Enum):
    high = "high"
    medium = "medium"
    low = "low"


class RiskProfile(str, Enum):
    conservative = "conservative"
    moderate = "moderate"
    aggressive = "aggressive"
    unknown = "unknown"


class FinancialProfileItem(BaseModel):
    label: str
    value: str
    confidence: Confidence


class Brief(BaseModel):
    call_summary: str
    readiness_score: int = Field(..., ge=1, le=10)
    financial_profile: List[FinancialProfileItem]
    key_concerns: List[str]
    suggested_questions: List[str]
    unknowns: List[str]
    next_steps: List[str]
    risk_profile: RiskProfile
    product_fit: str
