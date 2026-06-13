import os
import uuid
from flask import Flask, render_template, request, redirect, url_for, flash
from flask_sqlalchemy import SQLAlchemy
from werkzeug.utils import secure_filename
from datetime import datetime

app = Flask(__name__)

# ---- Configuration ----
# Use environment variable for DB (Render provides DATABASE_URL automatically)
DATABASE_URL = os.environ.get("DATABASE_URL")

if DATABASE_URL:
    DATABASE_URL = DATABASE_URL.replace("postgres://", "postgresql://", 1)
    app.config["SQLALCHEMY_DATABASE_URI"] = DATABASE_URL
else:
    app.config["SQLALCHEMY_DATABASE_URI"] = "postgresql://postgres:Vallarasu123@localhost:5432/infx_db"
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.secret_key = os.environ.get('SECRET_KEY', 'dev-secret-change-in-production')

# Upload folder (will be created in the project directory)
UPLOAD_FOLDER = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'uploads')
ALLOWED_EXTENSIONS = {'pdf', 'doc', 'docx'}
MAX_CONTENT_LENGTH = 5 * 1024 * 1024  # 5 MB
app.config['MAX_CONTENT_LENGTH'] = MAX_CONTENT_LENGTH
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

db = SQLAlchemy(app)

# ---- Database Models ----
class InternshipRequest(db.Model):
    __tablename__ = 'internship_requests'
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(120), nullable=False)
    contact_no = db.Column(db.String(15), nullable=False)
    department = db.Column(db.String(100), nullable=False)
    college_name = db.Column(db.String(200), nullable=False)
    study_year = db.Column(db.String(20), nullable=False)
    graduation_year = db.Column(db.String(4), nullable=False)
    skills = db.Column(db.Text, nullable=True)          # optional now
    resume_file_name = db.Column(db.String(255), nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class Contact(db.Model):
    __tablename__ = 'contacts'
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(120), nullable=False)
    message = db.Column(db.Text, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

# Create tables automatically when the app starts
with app.app_context():
    try:
        db.create_all()
        print("Database tables created successfully")
    except Exception as e:
        print(f"Database initialization error: {e}")
# ---- Helper ----
def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

# ---- Routes ----
@app.route('/')
def home():
    return render_template('home.html')

@app.route('/about')
def about():
    return render_template('about.html')

@app.route('/internship')
def internship():
    return render_template('internship.html')

@app.route('/contact')
def contact():
    return render_template('contact.html')

@app.route('/submit', methods=['POST'])
def submit():
    name = request.form.get('name', '').strip()
    email = request.form.get('email', '').strip()
    contact_no = request.form.get('contact_no', '').strip()
    department = request.form.get('department', '').strip()
    college_name = request.form.get('college_name', '').strip()
    study_year = request.form.get('study_year')
    graduation_year = request.form.get('graduation_year')
    skills = request.form.get('skills', '').strip()

    errors = []

    if not name or len(name) < 3:
        errors.append('Full name must be at least 3 characters.')
    if '@' not in email or '.' not in email:
        errors.append('A valid email address is required.')
    if not contact_no.isdigit() or len(contact_no) < 10:
        errors.append('Contact number must be at least 10 digits, numbers only.')
    if not department:
        errors.append('Degree department is required.')
    if not college_name:
        errors.append('College name is required.')
    valid_study_years = ['1st Year', '2nd Year', '3rd Year', '4th Year', 'Final Year']
    if study_year not in valid_study_years:
        errors.append('Invalid year of study.')
    valid_grad_years = [str(y) for y in range(2025, 2031)]
    if graduation_year not in valid_grad_years:
        errors.append('Invalid graduation year.')

    # Skills – optional
    if skills:
        skills_list = [s.strip() for s in skills.split(',') if s.strip()]
        skills = ', '.join(skills_list)
    else:
        skills = ''

    # File upload (optional)
    resume_filename = None
    if 'resume' in request.files:
        file = request.files['resume']
        if file.filename != '':
            if not allowed_file(file.filename):
                errors.append('Resume must be PDF, DOC, or DOCX.')
            else:
                original = secure_filename(file.filename)
                ext = original.rsplit('.', 1)[1].lower()
                unique = f"{uuid.uuid4().hex}.{ext}"
                file.save(os.path.join(app.config['UPLOAD_FOLDER'], unique))
                resume_filename = unique

    if errors:
        for err in errors:
            flash(err, 'error')
        return redirect(url_for('internship'))

    try:
        new_req = InternshipRequest(
            name=name, email=email, contact_no=contact_no,
            department=department, college_name=college_name,
            study_year=study_year, graduation_year=graduation_year,
            skills=skills, resume_file_name=resume_filename
        )
        db.session.add(new_req)
        db.session.commit()
        flash('Your internship request has been submitted successfully!', 'success')
    except Exception as e:
        db.session.rollback()
        flash('An error occurred while saving your request. Please try again.', 'error')
        app.logger.error(f'Database error: {e}')

    return redirect(url_for('internship'))

@app.route('/submit_contact', methods=['POST'])
def submit_contact():
    name = request.form.get('name', '').strip()
    email = request.form.get('email', '').strip()
    message = request.form.get('message', '').strip()

    errors = []
    if not name:
        errors.append('Name is required.')
    if not email or '@' not in email:
        errors.append('Valid email is required.')
    if not message:
        errors.append('Message cannot be empty.')

    if errors:
        for err in errors:
            flash(err, 'error')
        return redirect(url_for('contact'))

    try:
        new_contact = Contact(name=name, email=email, message=message)
        db.session.add(new_contact)
        db.session.commit()
        flash('Your message has been sent. We will get back to you soon!', 'success')
    except Exception as e:
        db.session.rollback()
        flash('Something went wrong. Please try again later.', 'error')
        app.logger.error(f'Contact DB error: {e}')

    return redirect(url_for('contact'))

if __name__ == '__main__':
    # For local development only; Render will use gunicorn
    app.run(debug=False)