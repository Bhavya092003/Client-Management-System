import os
from werkzeug.utils import secure_filename
from flask import Flask, flash, redirect, render_template, request, jsonify, url_for
from flask_sqlalchemy import SQLAlchemy
from models import db
from models.creator import Creator
from models.deal import Deal
from models.deal_history import DealHistory
from models.creator_history import CreatorHistory
from models.user import User
from models.note import Note
from datetime import datetime, timezone

app = Flask(__name__)
app.secret_key = "super-secret-key-change-this"

UPLOAD_FOLDER = "static/uploads"
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

# Database config (SQLite)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///shadow_operator.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER

db.init_app(app)


@app.route("/")
def dashboard():
    creators = Creator.query.all()

    creator_status_counts = {
        "Lead": Creator.query.filter_by(creator_status="Lead").count(),
        "Outreach": Creator.query.filter_by(creator_status="Outreach").count(),
        "Negotiating": Creator.query.filter_by(creator_status="Negotiating").count(),
        "Active": Creator.query.filter_by(creator_status="Active").count(),
        "Closed": Creator.query.filter_by(creator_status="Closed").count(),
        "Rejected": Creator.query.filter_by(creator_status="Rejected").count(),
        "No-Response": Creator.query.filter_by(creator_status="No-Response").count(),
        "Paused": Creator.query.filter_by(creator_status="Paused").count()
    }

    return render_template(
        "dashboard.html",
        creators=creators,
        creator_status_counts=creator_status_counts
    )

@app.route("/calculator", methods=["GET", "POST"])
def calculator():
    
    result = None
    message = None
    form_data = {}

    if request.method == "POST":
        form_data = request.form.to_dict()
        # print("Form action:", form_data.get("action"))
        action = form_data.get("action")
        profit_choice = form_data.get("profit_choice")
        profit = form_data.get("profit")

        if profit_choice != "custom":
            profit = profit_choice

        followers = int(form_data["followers"])
        engagement = float(form_data["engagement"])
        profit_percent = float(form_data["profit"])
        currency = form_data["currency"]
        cost = float(form_data["product_cost"])

        # Conversion logic
        if engagement < 1:
            conversion = 0.5
        elif engagement < 3:
            conversion = 1
        elif engagement <= 5:
            conversion = 1.5
        else:
            conversion = 2

        buyers = followers * (engagement / 100) * (conversion / 100)
        total_revenue = buyers * cost
        my_share = total_revenue * (profit_percent / 100)

        result = {
            "conversion": conversion,
            "buyers": round(buyers, 2),
            "deal": round(total_revenue, 2),
            "profit": round(my_share, 2),
            "currency": currency
        }

        # SAVE CREATOR
        if action == "save":
            # print("Save button clicked")

            # Check if creator already exists
            existing_creator = Creator.query.filter_by(
                username=form_data["username"],
                platform=form_data["platform"]
            ).first()

            if existing_creator:
                message = "Creator already exists"
            else:
                new_creator = Creator(
                    username=form_data["username"],
                    platform=form_data["platform"],
                    followers=followers,
                    engagement_rate=engagement,
                    expected_buyers=buyers
                )

                db.session.add(new_creator)
                db.session.commit()

                # print("Creator saved to DB")
                message = "Creator saved successfully!"

    return render_template("calculator.html", result=result, form_data=form_data, message=message)

@app.route("/update_creator_status", methods=["POST"])
def update_creator_status():
    data = request.get_json()

    creator_id = data.get("creator_id")
    new_creator_status = data.get("creator_status")

    creator = db.session.get(Creator, creator_id)

    if not creator:
        return jsonify({"success": False}), 400
    
    old_status = creator.creator_status

    creator.creator_status = new_creator_status
    creator.creator_status_updated_at = datetime.now()
    db.session.commit()

    if old_status != new_creator_status:
        db.session.add(CreatorHistory(
            creator_id=creator.id,
            action=f"Creator Status changed from {old_status} to {new_creator_status}"
        ))
        db.session.commit()

        return jsonify({"success": True})

@app.route("/add_note", methods=["POST"])
def add_note():
    creator_id = request.form["creator_id"]
    content = request.form["content"]

    note = Note(
        creator_id=creator_id,
        content=content
    )

    db.session.add(note)
    db.session.commit()

    return redirect(f"/creator/{creator_id}")

@app.route("/note/<int:note_id>/update", methods=["POST"])
def update_note(note_id):
    note = Note.query.get_or_404(note_id)

    content = request.json.get("content", "").strip()
    if not content:
        return jsonify({"success": False}), 400

    note.content = content
    db.session.commit()

    return jsonify({"success": True})

@app.route("/note/<int:note_id>/delete", methods=["POST"])
def delete_note(note_id):
    note = Note.query.get_or_404(note_id)

    db.session.delete(note)
    db.session.commit()

    return jsonify({"success": True})

@app.route("/creator/<int:creator_id>/deal/new", methods=["GET", "POST"])
def deal_create(creator_id):
    creator = Creator.query.get_or_404(creator_id)

    if request.method == "POST":
        deal = Deal(
            creator_id=creator.id,
            launched_on = request.form["launched_on"],
            product_name=request.form["product_name"],
            currency=request.form["currency"],
            expected_price=request.form["expected_price"],
            expected_buyers=request.form["expected_buyers"],
            my_cut_percentage=request.form["my_cut_percentage"],
            expected_revenue=request.form["expected_revenue"],
            expected_profit=request.form["expected_profit"],
            deal_status=request.form["deal_status"]
        )

        db.session.add(deal)
        db.session.commit()

        flash("Deal created successfully!", "success")
        return redirect(url_for("creator_detail", creator_id=creator.id))

    return render_template("deal_create.html", creator=creator)

@app.route("/deal/<int:deal_id>/edit", methods=["GET", "POST"])
def deal_edit(deal_id):
    deal = Deal.query.get_or_404(deal_id)
    creator = db.session.get(Creator, deal.creator_id)

    if request.method == "POST":
        old_status = deal.deal_status

        # 🔹 Store old values for comparison
        old_data = {
            "launched_on": deal.launched_on,
            "product_name": deal.product_name,
            "currency": deal.currency,
            "actual_price": deal.actual_price,
            "actual_buyers": deal.actual_buyers,
            "my_cut_percentage": deal.my_cut_percentage,
            "actual_revenue": deal.actual_revenue,
            "my_profit": deal.my_profit,
            "deal_status": deal.deal_status
        }

        # 🔹 Update deal (your original logic – unchanged)
        deal.launched_on = request.form["launched_on"]
        deal.product_name = request.form["product_name"]
        deal.currency = request.form["currency"]
        deal.actual_price = request.form["actual_price"]
        deal.actual_buyers = request.form["actual_buyers"]
        deal.my_cut_percentage = request.form["my_cut_percentage"]
        deal.actual_revenue = request.form["actual_revenue"]
        deal.my_profit = request.form["my_profit"]
        deal.deal_status = request.form["deal_status"]

        if old_status != deal.deal_status:
            deal.deal_status_updated_at = datetime.now()

        db.session.commit()

        # 🔹 Auto-log only the fields that changed
        for field, old_value in old_data.items():
            new_value = getattr(deal, field)

            if str(old_value) != str(new_value):
                db.session.add(DealHistory(
                    deal_id=deal.id,
                    action=f"{field.replace('_', ' ').title()} changed from {old_value} to {new_value}"
                ))

        db.session.commit()

        flash("Deal updated successfully!", "success")
        # return redirect(url_for("creator_detail", creator_id=creator.id))
        return redirect(url_for("deal_detail", deal_id=deal.id))

    return render_template("deal_edit.html", deal=deal, creator=creator)

@app.route("/deal/<int:deal_id>/add_note", methods=["POST"])
def add_deal_note(deal_id):
    note = Note(
        deal_id=deal_id,
        content=request.form["content"]
    )
    db.session.add(note)
    db.session.commit()
    return redirect(url_for("deal_detail", deal_id=deal_id))

@app.route("/deal/note/<int:note_id>/edit", methods=["POST"])
def edit_deal_note(note_id):
    data = request.get_json()
    note = Note.query.get_or_404(note_id)
    note.content = data["content"]
    db.session.commit()
    return {"success": True}

@app.route("/deal/note/<int:note_id>/delete", methods=["POST"])
def delete_deal_note(note_id):
    note = Note.query.get_or_404(note_id)
    db.session.delete(note)
    db.session.commit()
    return {"success": True}

@app.route("/deal/<int:deal_id>")
def deal_detail(deal_id):
    deal = db.session.get(Deal, deal_id)
    creator = db.session.get(Creator, deal.creator_id)

    # Fetch full deal history from DB
    history = DealHistory.query.filter_by(deal_id=deal_id)\
                               .order_by(DealHistory.created_at.desc())\
                               .all()

    # Fetch notes
    notes = Note.query.filter_by(deal_id=deal_id)\
                      .order_by(Note.created_at.desc())\
                      .all()

    return render_template(
        "deal_detail.html",
        deal=deal,
        creator=creator,
        history=history,
        notes=notes
    )

@app.route("/deals")
def deals():
    deals = Deal.query.order_by(Deal.created_at.desc()).all()

    deal_status_counts = {
        "Proposed": Deal.query.filter_by(deal_status="Proposed").count(),
        "Negotiating": Deal.query.filter_by(deal_status="Negotiating").count(),
        "Active": Deal.query.filter_by(deal_status="Active").count(),
        "Closed": Deal.query.filter_by(deal_status="Closed").count(),
        "Paused": Deal.query.filter_by(deal_status="Paused").count(),
        "Cancelled": Deal.query.filter_by(deal_status="Cancelled").count(),
    }
    return render_template("deal_dashboard.html", deals=deals, deal_status_counts=deal_status_counts)

@app.route("/creator/<int:creator_id>")
def creator_detail(creator_id):
    creator = db.session.get(Creator, creator_id)

    notes = Note.query.filter_by(
        creator_id=creator_id
    ).order_by(Note.created_at.desc()).all()

    deals = Deal.query.filter_by(creator_id=creator.id)\
                  .order_by(Deal.deal_status_updated_at.desc())\
                  .all()

    latest_deal = deals[0] if deals else None

    
    history = CreatorHistory.query.filter_by(creator_id=creator_id)\
        .order_by(CreatorHistory.created_at.desc())\
            .all()

    return render_template(
        "creator_detail.html",
        creator=creator,
        notes=notes,
        deals=deals,
        latest_deal=latest_deal,
        history=history
    )

# @app.route("/update_creator", methods=["POST"])
# def update_creator():
#     creator_id = request.form["creator_id"]

#     creator = db.session.get(Creator, creator_id)

#     if creator:
#         creator.username = request.form["username"]
#         creator.creator_name = request.form["creator_name"]
#         creator.niche = request.form["niche"]
#         creator.platform = request.form["platform"]
#         creator.followers = request.form["followers"]
#         creator.creator_status = request.form["creator_status"]
#         creator.email = request.form["email"]
#         creator.phone_number = request.form["phone_number"]

#         # Handle image upload
#         image = request.files.get("image")
#         if image and image.filename != "":
#             filename = secure_filename(image.filename)
#             image_path = os.path.join(app.config["UPLOAD_FOLDER"], filename)
#             image.save(image_path)
#             creator.image = filename

#         db.session.commit()

#     return redirect(f"/creator/{creator_id}")

@app.route("/update_creator", methods=["POST"])
def update_creator():
    creator_id = request.form["creator_id"]
    creator = db.session.get(Creator, creator_id)

    if not creator:
        return redirect("/")

    # 🔹 Store old values for comparison
    old_data = {
        "username": creator.username,
        "creator_name": creator.creator_name,
        "niche": creator.niche,
        "platform": creator.platform,
        "followers": creator.followers,
        "creator_status": creator.creator_status,
        "email": creator.email,
        "phone_number": creator.phone_number
    }

    # 🔹 Update creator
    creator.username = request.form["username"]
    creator.creator_name = request.form["creator_name"]
    creator.niche = request.form["niche"]
    creator.platform = request.form["platform"]
    creator.followers = request.form["followers"]
    creator.creator_status = request.form["creator_status"]
    creator.email = request.form["email"]
    creator.phone_number = request.form["phone_number"]

    # 🔹 Handle image upload
    image = request.files.get("image")
    if image and image.filename != "":
        filename = secure_filename(image.filename)
        image_path = os.path.join(app.config["UPLOAD_FOLDER"], filename)
        image.save(image_path)
        creator.image = filename

    db.session.commit()

    # 🔹 Auto-log only changed fields
    for field, old_value in old_data.items():
        new_value = getattr(creator, field)

        if str(old_value) != str(new_value):
            db.session.add(CreatorHistory(
                creator_id=creator.id,
                action=f"{field.replace('_', ' ').title()} changed from {old_value} to {new_value}"
            ))

    db.session.commit()

    return redirect(f"/creator/{creator_id}")


@app.route("/deal/<int:deal_id>/delete", methods=["POST"])
def delete_deal(deal_id):
    deal = db.session.get(Deal, deal_id)

    if not deal:
        return {"success": False}, 404

    db.session.delete(deal)
    db.session.commit()

    return {"success": True}

@app.route("/delete_creator/<int:creator_id>", methods=["POST"])
def delete_creator(creator_id):
    creator = Creator.query.get_or_404(creator_id)

    if not creator:
        return redirect("/")

    # 1. Delete image file if exists
    if creator.image:
        image_path = os.path.join(app.root_path, "static", "uploads", creator.image)
        if os.path.exists(image_path):
            os.remove(image_path)
            
    db.session.delete(creator)
    db.session.commit()
    
    return redirect("/")



if __name__ == "__main__":
    with app.app_context():
        db.create_all()
    # app.run(debug=True)
    app.run(host="0.0.0.0", port=5000, debug=True)

