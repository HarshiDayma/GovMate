from app import db
from datetime import datetime

class Feedback(db.Model):

    __tablename__ = "feedback"

    id = db.Column(
        db.Integer,
        primary_key=True
    )

    citizen_name = db.Column(
        db.String(100),
        nullable=False
    )

    department = db.Column(
        db.String(100),
        nullable=False
    )

    feedback = db.Column(
        db.Text,
        nullable=False
    )

    rating = db.Column(
        db.Integer,
        nullable=False
    )

    created_at = db.Column(
        db.DateTime,
        default=datetime.utcnow
    )

    sentiment = db.Column(
        db.String(20),
        default="Neutral"
    )