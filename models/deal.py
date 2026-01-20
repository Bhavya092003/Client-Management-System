from datetime import datetime
from . import db

class Deal(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    creator_id = db.Column(db.Integer, db.ForeignKey('creator.id'), nullable=False)

    product_name = db.Column(db.String(200), nullable=False)
    launched_on = db.Column(db.String(100))
    my_cut_percentage = db.Column(db.Float, nullable=False)

    currency = db.Column(db.String(10))     # USD, INR, EUR
    expected_price = db.Column(db.Float)   # price per unit
    expected_buyers = db.Column(db.Integer)                # estimated buyers
    expected_revenue = db.Column(db.Float)                 # buyers * price
    expected_profit = db.Column(db.Float)                  # revenue * cut

    actual_price = db.Column(db.Float)   # price per unit
    actual_buyers = db.Column(db.Integer)
    actual_revenue = db.Column(db.Float)
    my_profit = db.Column(db.Float)

    deal_status = db.Column(db.String(50), default="Proposed")
    deal_status_updated_at = db.Column(db.DateTime, default=datetime.now)
    created_at = db.Column(db.DateTime, default=datetime.now)


    history = db.relationship(
        "DealHistory",
        backref="deal",
        cascade="all, delete-orphan"
    )

    notes = db.relationship(
        "Note",
        backref="deal",
        cascade="all, delete-orphan"
    )