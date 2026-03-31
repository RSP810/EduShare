# ============================================================
# models.py — Database models for EduShare
# Copilot helped scaffold the SQLAlchemy model structure.
# ============================================================

from flask_sqlalchemy import SQLAlchemy

# Create SQLAlchemy instance here so it can be imported into app.py
db = SQLAlchemy()


# ------------------------------------------------------------
# Resource model
# Stores uploaded file details and metadata
# ------------------------------------------------------------
class Resource(db.Model):
    id = db.Column(db.Integer, primary_key=True)  # Unique ID for each resource
    title = db.Column(db.String(200), nullable=False)  # Note title
    subject = db.Column(db.String(100), nullable=False)  # Subject/category
    description = db.Column(db.Text, nullable=False)  # Short description of the resource
    filename = db.Column(db.String(255), nullable=False)  # Saved file name

    def __repr__(self):
        return f"<Resource {self.title}>"