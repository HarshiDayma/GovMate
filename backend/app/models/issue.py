from app.extensions import db

class Issue(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200))
    tracking_id = db.Column(db.String(20), unique=True, nullable=False)
    description = db.Column(db.Text)
    issue_type = db.Column(db.String(100))
    image = db.Column(db.String(300))
    latitude = db.Column(db.Float)
    longitude = db.Column(db.Float)
    status = db.Column(db.String(50), default="Pending")
    address = db.Column(db.String(300))
    main_area = db.Column(db.String(100))
    department = db.Column(db.String(100))