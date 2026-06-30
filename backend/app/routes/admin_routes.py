from flask import Blueprint, render_template, request, redirect, session, url_for, jsonify
from app.models import Admin, Issue
from app.models.feedback import Feedback
from app.extensions import db
from collections import Counter

admin_bp = Blueprint("admin", __name__)

# =========================================================
# 🔐 LOGIN
# =========================================================

@admin_bp.route("/login", methods=["GET", "POST"])
def login():

    print("LOGIN ROUTE HIT")

    if request.method == "POST":

        username = request.form.get("username")
        password = request.form.get("password")

        print("USERNAME:", username)
        print("PASSWORD:", password)

        admin = Admin.query.filter_by(username=username).first()

        print("ADMIN FOUND:", admin)

        if admin and admin.password == password:

            print("LOGIN SUCCESS")

            session["admin"] = admin.username

            return redirect(url_for("admin.dashboard"))

        else:
            print("LOGIN FAILED")

    return render_template("admin_login.html")


# =========================================================
# 🚪 LOGOUT
# =========================================================

@admin_bp.route("/logout")
def logout():

    session.pop("admin", None)

    return redirect("/admin/login")


# =========================================================
# 📊 DASHBOARD
# =========================================================

@admin_bp.route("/dashboard")
def dashboard():

    if "admin" not in session:
        return redirect("/admin/login")

    # =====================================================
    # 📦 FETCH ISSUES
    # =====================================================

    issues = Issue.query.all()

    # =====================================================
    # ⭐ FETCH FEEDBACKS
    # =====================================================

    feedbacks = Feedback.query.order_by(
        Feedback.created_at.desc()
    ).all()

    # =====================================================
    # 📊 ISSUE STATS
    # =====================================================

    total = len(issues)

    pending = len([
        i for i in issues
        if i.status == "Pending"
    ])

    working = len([
        i for i in issues
        if i.status == "Working"
    ])

    resolved = len([
        i for i in issues
        if i.status == "Resolved"
    ])

    # =====================================================
    # ⭐ FEEDBACK STATS
    # =====================================================

    total_feedbacks = len(feedbacks)

    avg_rating = 0

    if total_feedbacks > 0:

        avg_rating = round(

            sum([
                f.rating for f in feedbacks
            ]) / total_feedbacks,

            1
        )

    # =====================================================
    # 🧠 AREA EXTRACTION
    # =====================================================

    KNOWN_AREAS = [

        "dharampeth",
        "sitabuldi",
        "manish nagar",
        "hingna",
        "wardhaman nagar",
        "sadar",
        "nandanvan",
        "pratap nagar",
        "mihan",
        "ajni",
        "lakadganj",
        "jaripatka",
        "khamla",
        "trimurti nagar",
        "ravinagar",
        "ramdaspeth",
        "civil lines",
        "gandhibagh",
        "itwari",
        "nari",
        "bajaj nagar",
        "wadi"
    ]

    def extract_area(address):

        if not address:
            return None

        addr = address.lower()

        for area in KNOWN_AREAS:

            if area in addr:
                return area

        parts = address.split(",")

        if len(parts) >= 2:
            return parts[-2].strip().lower()

        return parts[0].strip().lower()

    areas = [
        extract_area(i.address)
        for i in issues
        if i.address
    ]

    areas = [a for a in areas if a]

    top_area_data = Counter(areas).most_common(1)

    top_area = (
        top_area_data[0][0].title()
        if top_area_data
        else "No Data"
    )

    # =====================================================
    # 🗺️ JSON FOR MAP
    # =====================================================

    issues_json = [

        {
            "id": i.id,
            "title": i.title,
            "address": i.address,
            "status": i.status,
            "latitude": i.latitude,
            "longitude": i.longitude
        }

        for i in issues
    ]

    # =====================================================
    # 🔥 PRIORITY DETECTION
    # =====================================================

    HIGH_PRIORITY = [

        "fire hazard",
        "open manhole",
        "loose wires",
        "electric pole damage",
        "transformer issue",
        "accident",
        "road obstruction",
        "flooding",
        "water logging",
        "tree fallen",
        "unsafe area",
        "theft"
    ]

    MEDIUM_PRIORITY = [

        "pothole",
        "road damage",
        "broken footpath",
        "street light",
        "damaged divider",
        "drain blockage",
        "sewage leakage",
        "illegal dumping",
        "water leakage",
        "no water supply",
        "contaminated water",
        "broken pipeline",
        "power cut",
        "traffic signal",
        "illegal parking",
        "stray animals"
    ]

    priority_map = {

        "high": [],
        "medium": [],
        "low": []
    }

    for i in issues:

        title_text = (i.title or "")

        title = title_text.lower().strip()

        if any(p in title for p in HIGH_PRIORITY):

            priority_map["high"].append(title_text)

        elif any(p in title for p in MEDIUM_PRIORITY):

            priority_map["medium"].append(title_text)

        else:

            priority_map["low"].append(title_text)

    priority_map["high"] = list(
        set(priority_map["high"])
    ) or ["No high priority issues"]

    priority_map["medium"] = list(
        set(priority_map["medium"])
    ) or ["No medium priority issues"]

    priority_map["low"] = list(
        set(priority_map["low"])
    ) or ["No low priority issues"]

    feedbacks = Feedback.query.order_by(
        Feedback.created_at.desc()
    ).all()

    positive_count = len([
        f for f in feedbacks
        if f.sentiment == "Positive"
    ])

    negative_count = len([
        f for f in feedbacks
        if f.sentiment == "Negative"
    ])

    neutral_count = len([
        f for f in feedbacks
        if f.sentiment == "Neutral"
    ])

    # =====================================================
    # 🚀 FINAL RENDER
    # =====================================================

    return render_template(

        "admin_dashboard.html",

        issues=issues,

        feedbacks=feedbacks,

        issues_json=issues_json,

        total=total,

        pending=pending,

        working=working,

        resolved=resolved,

        top_area=top_area,

        total_feedbacks=total_feedbacks,

        avg_rating=avg_rating,

        high_priority=priority_map["high"],

        medium_priority=priority_map["medium"],

        low_priority=priority_map["low"],

        positive_count=positive_count,

        negative_count=negative_count,

        neutral_count=neutral_count,
    )


# =========================================================
# 🔄 UPDATE ISSUE STATUS
# =========================================================

@admin_bp.route("/update/<int:id>/<status>")
def update_status(id, status):

    if "admin" not in session:
        return redirect("/admin/login")

    issue = Issue.query.get(id)

    issue.status = status

    db.session.commit()

    return redirect("/admin/dashboard")


# =========================================================
# ❌ DELETE ISSUE
# =========================================================

@admin_bp.route("/delete/<int:id>")
def delete(id):

    if "admin" not in session:
        return redirect("/admin/login")

    issue = Issue.query.get(id)

    db.session.delete(issue)

    db.session.commit()

    return redirect("/admin/dashboard")


# =========================================================
# ❌ DELETE FEEDBACK
# =========================================================

@admin_bp.route("/delete-feedback/<int:id>")
def delete_feedback(id):

    if "admin" not in session:
        return redirect("/admin/login")

    feedback = Feedback.query.get(id)

    db.session.delete(feedback)

    db.session.commit()

    return redirect("/admin/dashboard")