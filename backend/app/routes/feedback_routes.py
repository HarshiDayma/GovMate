from flask import Blueprint, request, jsonify
from app.extensions import db
from app.models.feedback import Feedback

from textblob import TextBlob

feedback_bp = Blueprint("feedback", __name__)

# ======================================================
# 🤖 SENTIMENT FUNCTION
# ======================================================

def detect_sentiment(text):

    analysis = TextBlob(text)

    polarity = analysis.sentiment.polarity

    if polarity > 0:
        return "Positive"

    elif polarity < 0:
        return "Negative"

    return "Neutral"

# ======================================================
# 🚀 SUBMIT FEEDBACK
# ======================================================

@feedback_bp.route("/submit", methods=["POST"])
def submit_feedback():

    data = request.get_json()

    feedback_text = data.get("feedback")

    sentiment = detect_sentiment(feedback_text)

    new_feedback = Feedback(

        citizen_name=data.get("citizen_name"),

        department=data.get("department"),

        feedback=feedback_text,

        rating=data.get("rating"),

        sentiment=sentiment
    )

    db.session.add(new_feedback)

    db.session.commit()

    return jsonify({
        "message": "Feedback submitted successfully",
        "sentiment": sentiment
    })

# ======================================================
# 📋 GET ALL FEEDBACK
# ======================================================

@feedback_bp.route("/all")
def get_all_feedback():

    feedbacks = Feedback.query.order_by(
        Feedback.created_at.desc()
    ).all()

    data = []

    for f in feedbacks:

        data.append({

            "id": f.id,

            "citizen_name": f.citizen_name,

            "department": f.department,

            "feedback": f.feedback,

            "rating": f.rating,

            "sentiment": f.sentiment,

            "created_at": f.created_at.strftime("%d %b %Y")
        })

    return jsonify(data)