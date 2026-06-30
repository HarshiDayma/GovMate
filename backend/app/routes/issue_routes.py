from flask import Blueprint, request, jsonify
from app.extensions import db
from app.models.issue import Issue
import os
import time
import uuid
from flask import render_template
from geopy.geocoders import Nominatim
from geopy.exc import GeocoderTimedOut

issue_bp = Blueprint("issues", __name__)

# 📁 Upload folder
UPLOAD_FOLDER = os.path.join("app", "media")
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

# 🌍 Geolocator
geolocator = Nominatim(user_agent="civic_app")

# 🔑 TRACKING ID GENERATOR
def generate_tracking_id():
    return "ISSUE-" + str(uuid.uuid4())[:8].upper()

# 🔁 SAFE GEOCODING
def get_coordinates(address):
    try:
        location = geolocator.geocode(address + ", India", timeout=10)
        if location:
            return location.latitude, location.longitude
    except GeocoderTimedOut:
        try:
            location = geolocator.geocode(address + ", India", timeout=10)
            if location:
                return location.latitude, location.longitude
        except:
            pass
    return None, None


# 📥 GET ALL ISSUES
@issue_bp.route("/", methods=["GET"])
def get_issues():
    issues = Issue.query.all()

    data = []
    for issue in issues:
        data.append({
            "id": issue.id,
            "tracking_id": issue.tracking_id,
            "title": issue.title,
            "description": issue.description,
            "issue_type": issue.issue_type,
            "department": issue.department,
            "address": issue.address,
            "latitude": issue.latitude,
            "longitude": issue.longitude,
            "image": issue.image,
            "status": issue.status
        })

    return jsonify(data)


# 🔍 TRACK ISSUE
@issue_bp.route("/track/<string:tracking_id>", methods=["GET"])
def get_issue(tracking_id):
    issue = Issue.query.filter_by(tracking_id=tracking_id).first()

    if not issue:
        return jsonify({"error": "Issue not found"}), 404

    return jsonify({
        "tracking_id": issue.tracking_id,
        "title": issue.title,
        "status": issue.status
    })

# 🏢 ISSUE → DEPARTMENT MAPPING
DEPARTMENT_MAP = {

    # Infrastructure
    "Potholes": "Road Department",
    "Road Damage": "Road Department",
    "Broken Footpath": "Road Department",
    "Street Light Not Working": "Electricity Department",
    "Open Manhole": "Drainage Department",
    "Damaged Divider": "Road Department",

    # Sanitation
    "Garbage Not Collected": "Sanitation Department",
    "Drain Blockage": "Drainage Department",
    "Sewage Leakage": "Drainage Department",
    "Overflowing Dustbin": "Sanitation Department",
    "Illegal Dumping": "Sanitation Department",

    # Water
    "Water Leakage": "Water Supply Department",
    "No Water Supply": "Water Supply Department",
    "Contaminated Water": "Water Supply Department",
    "Broken Pipeline": "Water Supply Department",

    # Electricity
    "Power Cut": "Electricity Department",
    "Loose Wires": "Electricity Department",
    "Electric Pole Damage": "Electricity Department",
    "Transformer Issue": "Electricity Department",

    # Traffic
    "Traffic Signal Not Working": "Traffic Police Department",
    "Illegal Parking": "Traffic Police Department",
    "Road Obstruction": "Traffic Police Department",
    "Accident-prone Area": "Traffic Police Department",

    # Environment
    "Water Logging": "Disaster Management",
    "Flooding": "Disaster Management",
    "Tree Fallen": "Garden Department",
    "Air Pollution": "Pollution Control Board",
    "Noise Pollution": "Pollution Control Board",

    # Public Safety
    "Stray Animals": "Animal Control Department",
    "Fire Hazard": "Fire Department",
    "Unsafe Area": "Police Department",
    "Theft / Suspicious Activity": "Police Department",

    # Public Services
    "Government Office Issue": "Municipal Corporation",
    "School/College Issue": "Education Department",
    "Hospital Issue": "Health Department",

    # Default
    "Other": "General Department"
}

# 📤 CREATE ISSUE (🔥 FIXED)
@issue_bp.route("/", methods=["POST"])
def create_issue():

    title = request.form.get("title")
    description = request.form.get("description")
    issue_type = request.form.get("issue_type")
    address = request.form.get("address")

    # 🌍 Convert address → lat/lng
    latitude, longitude = get_coordinates(address)

    if latitude is None:
        print("⚠️ Geocoding failed for:", address)
        latitude, longitude = 0.0, 0.0

    # 📸 Image upload
    # 📸 IMAGE UPLOAD
    from werkzeug.utils import secure_filename

    file = request.files.get("image")

    filename = None

    if file and file.filename != "":

        # secure filename
        filename = str(int(time.time())) + "_" + secure_filename(file.filename)

        # save inside app/media
        media_path = os.path.join("app", "media", filename)

        file.save(media_path)
    
    # 🏢 AUTO ASSIGN DEPARTMENT
    department = DEPARTMENT_MAP.get(issue_type, "General Department")

    # 🔑 IMPORTANT FIX: tracking_id added
    tracking_id = generate_tracking_id()

    issue = Issue(
        title=title,
        description=description,
        issue_type=issue_type,
        address=address,
        latitude=latitude,
        longitude=longitude,
        image=filename,
        status="Pending",
        tracking_id=tracking_id,   # ✅ FIX HERE
        department=department
    )

    db.session.add(issue)
    db.session.commit()

    return render_template(
        "issue_success.html",
        tracking_id=tracking_id
    )


# 🧪 TEST ROUTE
@issue_bp.route("/add-test", methods=["GET"])
def add_test():

    issue = Issue(
        title="Garbage issue",
        description="Garbage not collected",
        issue_type="Garbage",
        address="Pune",
        latitude=19.99,
        longitude=73.78,
        status="Pending",
        tracking_id=generate_tracking_id()  # ✅ FIX HERE TOO
    )

    db.session.add(issue)
    db.session.commit()

    return "Test data added ✅"