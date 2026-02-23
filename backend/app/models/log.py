"""
HabitLog SQLAlchemy Model

Records each daily habit completion. Pure persistence — no validation.
"""
from datetime import datetime
from app import db


class HabitLog(db.Model):
    __tablename__ = "habit_logs"

    id = db.Column(db.Integer, primary_key=True)
    contract_id = db.Column(
        db.Integer, db.ForeignKey("habit_contracts.id"), nullable=False
    )
    completed_date = db.Column(db.Date, nullable=False)
    
    # Proof of Work
    proof_text = db.Column(db.Text, nullable=True)
    proof_image_url = db.Column(db.String(500), nullable=True)
    
    # Verification Status: pending, approved, rejected
    verification_status = db.Column(db.String(20), default="pending", nullable=False)
    admin_comment = db.Column(db.Text, nullable=True)
    
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)

    # Back-reference to contract
    contract = db.relationship("HabitContract", back_populates="logs")

    # Prevent duplicate logs for the same contract + day
    __table_args__ = (
        db.UniqueConstraint("contract_id", "completed_date", name="uq_contract_date"),
    )

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "contract_id": self.contract_id,
            "completed_date": self.completed_date.isoformat(),
            "proof_text": self.proof_text,
            "proof_image_url": self.proof_image_url,
            "verification_status": self.verification_status,
            "admin_comment": self.admin_comment,
            "created_at": self.created_at.isoformat(),
        }
