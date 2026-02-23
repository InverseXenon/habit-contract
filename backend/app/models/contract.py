"""
HabitContract SQLAlchemy Model

Pure persistence layer — NO validation logic here.
Validation belongs in schemas (Pydantic).
"""
import enum
from datetime import datetime
from app import db


class ContractStatus(str, enum.Enum):
    DRAFT = "DRAFT"
    ACTIVE = "ACTIVE"
    COMPLETED = "COMPLETED"
    FAILED = "FAILED"
    CANCELLED = "CANCELLED"


class HabitContract(db.Model):
    __tablename__ = "habit_contracts"

    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text, nullable=True)
    start_date = db.Column(db.Date, nullable=False)
    end_date = db.Column(db.Date, nullable=False)
    required_frequency_per_week = db.Column(db.Integer, nullable=False)
    status = db.Column(
        db.Enum(ContractStatus),
        default=ContractStatus.DRAFT,
        nullable=False,
    )
    
    # Financial Stake Fields
    stake_amount = db.Column(db.Integer, default=0, nullable=False)
    is_paid = db.Column(db.Boolean, default=False, nullable=False)
    payment_status = db.Column(db.String(50), default="unpaid", nullable=False) # unpaid, pending, active, refunded, forfeited
    
    # Stripe Integration
    stripe_session_id = db.Column(db.String(255), nullable=True)
    stripe_payment_intent_id = db.Column(db.String(255), nullable=True)
    
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    updated_at = db.Column(
        db.DateTime,
        default=datetime.utcnow,
        onupdate=datetime.utcnow,
        nullable=False,
    )

    # Relationship
    logs = db.relationship("HabitLog", back_populates="contract", cascade="all, delete-orphan")

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "title": self.title,
            "description": self.description,
            "start_date": self.start_date.isoformat(),
            "end_date": self.end_date.isoformat(),
            "required_frequency_per_week": self.required_frequency_per_week,
            "status": self.status.value,
            "stake_amount": self.stake_amount,
            "is_paid": self.is_paid,
            "payment_status": self.payment_status,
            "created_at": self.created_at.isoformat(),
            "updated_at": self.updated_at.isoformat(),
            "total_logs": len(self.logs),
        }
