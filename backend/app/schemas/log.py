from datetime import date, datetime
from typing import Optional
from pydantic import BaseModel, field_validator

class LogCreateSchema(BaseModel):
    completed_date: date
    proof_text: Optional[str] = None
    proof_image_url: Optional[str] = None

    @field_validator("completed_date")
    @classmethod
    def not_a_string_date(cls, v: date) -> date:
        return v


class LogResponseSchema(BaseModel):
    id: int
    contract_id: int
    completed_date: date
    proof_text: Optional[str]
    proof_image_url: Optional[str]
    verification_status: str
    admin_comment: Optional[str]
    created_at: datetime

    model_config = {"from_attributes": True}
