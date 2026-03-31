# ============================================================
# app.py — Main Flask app for EduShare
# Copilot suggested the upload + file handling structure.
# ============================================================

import os
from flask import Flask, render_template, request, redirect, url_for, send_from_directory, flash
from werkzeug.utils import secure_filename

from models import db, Resource

# ------------------------------------------------------------
# Flask app configuration
# ------------------------------------------------------------
app = Flask(__name__)

# Secret key is needed for flash messages
app.config['SECRET_KEY'] = 'edushare_secret_key'

# SQLite database configuration
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///app.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

# Folder where uploaded files will be stored
app.config['UPLOAD_FOLDER'] = 'uploads'

# Allowed file extensions for safety
app.config['ALLOWED_EXTENSIONS'] = {'pdf', 'doc', 'docx', 'ppt', 'pptx', 'txt'}

# Initialize database with app
db.init_app(app)


# ------------------------------------------------------------
# Helper function to validate uploaded file type
# ------------------------------------------------------------
def allowed_file(filename):
    # Check if file has an extension and if it's in allowed list
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in app.config['ALLOWED_EXTENSIONS']


# ------------------------------------------------------------
# Home page
# ------------------------------------------------------------
@app.route('/')
def index():
    return render_template('index.html')


# ------------------------------------------------------------
# Upload page
# Handles GET (show form) and POST (upload file)
# ------------------------------------------------------------
@app.route('/upload', methods=['GET', 'POST'])
def upload():
    if request.method == 'POST':
        # Get form data
        title = request.form.get('title')
        subject = request.form.get('subject')
        description = request.form.get('description')
        file = request.files.get('file')

        # Basic validation
        if not title or not subject or not description or not file:
            flash('Please fill all fields and select a file.', 'danger')
            return redirect(url_for('upload'))

        # Check if file type is allowed
        if file and allowed_file(file.filename):
            # secure_filename prevents unsafe file names
            filename = secure_filename(file.filename)

            # Full path where file will be saved
            file_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)

            # Save file to uploads folder
            file.save(file_path)

            # Create new resource entry in DB
            new_resource = Resource(
                title=title,
                subject=subject,
                description=description,
                filename=filename
            )

            # Add and commit to database
            db.session.add(new_resource)
            db.session.commit()

            flash('Resource uploaded successfully!', 'success')
            return redirect(url_for('resources'))

        else:
            flash('Invalid file type. Allowed: PDF, DOC, DOCX, PPT, PPTX, TXT', 'warning')
            return redirect(url_for('upload'))

    return render_template('upload.html')


# ------------------------------------------------------------
# Resources page
# Shows all uploaded resources
# Also supports filtering by subject
# ------------------------------------------------------------
@app.route('/resources')
def resources():
    search_subject = request.args.get('subject')

    # If user entered subject filter, show matching records only
    if search_subject:
        resources = Resource.query.filter(Resource.subject.ilike(f"%{search_subject}%")).all()
    else:
        # Otherwise show all resources
        resources = Resource.query.all()

    return render_template('resources.html', resources=resources, search_subject=search_subject)


# ------------------------------------------------------------
# Download route
# Lets users download uploaded files
# ------------------------------------------------------------
@app.route('/download/<filename>')
def download_file(filename):
    return send_from_directory(app.config['UPLOAD_FOLDER'], filename, as_attachment=True)


# ------------------------------------------------------------
# Create DB tables before first run
# ------------------------------------------------------------
with app.app_context():
    db.create_all()

    # Create uploads folder if it doesn't exist
    if not os.path.exists(app.config['UPLOAD_FOLDER']):
        os.makedirs(app.config['UPLOAD_FOLDER'])


# ------------------------------------------------------------
# Run the Flask app
# ------------------------------------------------------------
if __name__ == '__main__':
    app.run(debug=True)