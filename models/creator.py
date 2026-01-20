from datetime import datetime
from . import db

class Creator(db.Model):
    id = db.Column(db.Integer, primary_key=True)

    username = db.Column(db.String(100), nullable=False)
    creator_name = db.Column(db.String(100))
    platform = db.Column(db.String(50), nullable=False)
    followers = db.Column(db.Integer, nullable=False)

    email = db.Column(db.String(120))
    phone_number = db.Column(db.String(50))
    image = db.Column(db.String(255))
    
    niche = db.Column(db.String(100))
    engagement_rate = db.Column(db.Float, nullable=False)
    expected_buyers = db.Column(db.Float, nullable=False)

    creator_status = db.Column(db.String(50), default="Lead")   # 👈 NEW
    creator_status_updated_at = db.Column(db.DateTime, default=datetime.now)

    listed_on = db.Column(db.DateTime, default=datetime.now)

    __table_args__ = (
        db.UniqueConstraint('username', 'platform', name='unique_creator_platform'),
    )

    # 🔥 ADD THESE
    deals = db.relationship(
        "Deal",
        backref="creator",
        cascade="all, delete-orphan"
    )

    notes = db.relationship(
        "Note",
        backref="creator",
        cascade="all, delete-orphan"
    )

    history = db.relationship(
    "CreatorHistory",
    backref="creator",
    cascade="all, delete-orphan"
)
