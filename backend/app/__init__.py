from flask import Flask, render_template, request, jsonify,send_from_directory
from .extensions import db, migrate
from flask_cors import CORS
from groq import Groq
import os 
from app.models.feedback import Feedback
from app.models.user import User
from .extensions import login_manager
from flask_login import login_required
from dotenv import load_dotenv

load_dotenv()
# 🔑 Groq client (AI brain)
client = Groq(
    api_key=os.getenv("GROQ_API_KEY")
)

SYSTEM_PROMPT = """
You are a Smart Civic Assistant AI.

Help users with civic problems like:
- water leakage
- garbage issues
- electricity
- roads
- complaints

Always:
- give practical step-by-step solutions
- keep answers short and useful
- behave like a real municipal helper assistant
"""

def create_app():
    app = Flask(__name__)
    CORS(app)

    # Config
    app.config['SECRET_KEY'] = 'secret'
    app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///site.db'
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False


    # Init extensions
    db.init_app(app)
    migrate.init_app(app, db)
    login_manager.init_app(app)

    # Register API routes
    from .routes.issue_routes import issue_bp
    app.register_blueprint(issue_bp, url_prefix="/api/issues")

    from .routes.admin_routes import admin_bp
    app.register_blueprint(admin_bp, url_prefix="/admin")

    from .routes.feedback_routes import feedback_bp
    app.register_blueprint(
    feedback_bp,
    url_prefix="/feedback")

    from .routes.auth_routes import auth_bp
    app.register_blueprint(auth_bp)

    # =========================
    # 🧠 AI CHATBOT API (NEW)
    # =========================
    @app.route("/chat", methods=["POST"])
    def chat():

        data = request.get_json()
        user_message = data.get("message")

        response = client.chat.completions.create(
            model="llama-3.1-8b-instant",
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": user_message}
            ]
        )

        return jsonify({
            "reply": response.choices[0].message.content
        })
    
    @login_manager.user_loader
    def load_user(user_id):
        return User.query.get(int(user_id))

    # =========================
    # PAGE ROUTES
    # =========================
    @app.route("/")
    @login_required
    def home():
        return render_template("index.html")

    @app.route("/report")
    def report():
        return render_template("report.html")

    @app.route("/issues")
    def issues():
        return render_template("issues.html")

    @app.route("/chatbot")
    def chatbot():
        return render_template("chatbot.html")

    @app.route("/contact")
    def contact():
        return render_template("contact.html")

    @app.route("/status")
    def status():
        return render_template("status.html")
    
    media_path = os.path.join(app.root_path, "media")

    @app.route('/media/<filename>')
    def media(filename):
        return send_from_directory(media_path, filename)
    
    @app.route('/schemes')
    def schemes():
        return render_template('schemes.html')
    
    @app.route('/document-services')
    def document_services():
        return render_template('document-services.html')
    
    @app.route("/feedback")
    def feedback():
        return render_template("feedback.html")
    
    @app.route('/help')
    def help_page():
        return render_template('help.html')
    
    @app.route("/news")
    def news():
        return render_template("news.html")
    
    @app.route("/profile")
    def profile():
        user = {
            "name": "Citizen User",
            "email": "user@govmate.in",
            "phone": "9999999999",
            "city": "Mumbai"
        }
        return render_template("profile.html", user=user)


    @app.route("/settings")
    def settings():
        return render_template("settings.html")


    return app