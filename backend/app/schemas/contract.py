"""
Contract Pydantic Schemas (v2)

Input validation and output serialization for HabitContract.
"""
from datetime import date, datetime
from typing import Optional
from pydantic import BaseModel, field_validator, model_validator


class ContractCreateSchema(BaseModel):
    title: str
    description: Optional[str] = None
    start_date: date
    end_date: date
    required_frequency_per_week: int
    stake_amount: Optional[int] = 0

    @field_validator("title")
    @classmethod
    def title_not_empty(cls, v: str) -> str:
        v = v.strip()
        if not v:
            raise ValueError("Title cannot be empty.")
        if len(v) > 200:
            raise ValueError("Title must be 200 characters or fewer.")
        return v

    @field_validator("required_frequency_per_week")
    @classmethod
    def frequency_in_range(cls, v: int) -> int:
        if v < 1 or v > 7:
            raise ValueError("Frequency must be between 1 and 7 days per week.")
        return v

    @field_validator("stake_amount")
    @classmethod
    def stake_not_negative(cls, v: int) -> int:
        if v < 0:
            raise ValueError("Stake amount cannot be negative.")
        return v

    @model_validator(mode="after")
    def end_after_start(self) -> "ContractCreateSchema":
        if self.end_date <= self.start_date:
            raise ValueError("end_date must be after start_date.")
        return self


class ContractUpdateSchema(BaseModel):
    """Only DRAFT contracts can be updated."""
    title: Optional[str] = None
    description: Optional[str] = None
    start_date: Optional[date] = None
    end_date: Optional[date] = None
    required_frequency_per_week: Optional[int] = None
    stake_amount: Optional[int] = None

    @field_validator("required_frequency_per_week")
    @classmethod
    def frequency_in_range(cls, v: Optional[int]) -> Optional[int]:
        if v is not None and (v < 1 or v > 7):
            raise ValueError("Frequency must be between 1 and 7 days per week.")
        return v


class ContractResponseSchema(BaseModel):
    id: int
    title: str
    description: Optional[str]
    start_date: date
    end_date: date
    required_frequency_per_week: int
    status: str
    stake_amount: int
    is_paid: bool
    payment_status: str
    stripe_session_id: Optional[str]
    stripe_payment_intent_id: Optional[str]
    total_logs: int
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}
    
    @field_validator("stake_amount", mode="before")
    @classmethod
    def parse_stake(cls, v):
        return v or 0
