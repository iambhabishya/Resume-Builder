from flask import (
    Flask, render_template, request, jsonify,
    redirect, url_for, flash
)
from flask_login import LoginManager, login_required, current_user
from config import Config
from models import db, bcrypt, User, Resume
from auth import auth_bp
from ai_engine import (
    generate_summary, enhance_skills,
    enhance_experience, enhance_projects,
    get_resume_tips, generate_cover_letter
)

# ==================== APP SETUP ====================

app = Flask(__name__)
app.config.from_object(Config)

# Initialize extensions
db.init_app(app)
bcrypt.init_app(app)

login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = "auth.login"
login_manager.login_message_category = "info"

# Register blueprints
app.register_blueprint(auth_bp, url_prefix="/auth")


@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))


# Create tables
with app.app_context():
    db.create_all()


# ==================== PUBLIC ROUTES ====================

@app.route("/")
def home():
    """Landing page."""
    return render_template("index.html")


# ==================== DASHBOARD ====================

@app.route("/dashboard")
@login_required
def dashboard():
    """User dashboard with saved resumes."""
    resumes = Resume.query.filter_by(user_id=current_user.id) \
        .order_by(Resume.updated_at.desc()).all()
    return render_template("dashboard.html", resumes=resumes)


# ==================== RESUME BUILDER ====================

@app.route("/builder")
@app.route("/builder/<int:resume_id>")
@login_required
def builder(resume_id=None):
    """Resume builder form."""
    resume = None
    if resume_id:
        resume = Resume.query.filter_by(
            id=resume_id, user_id=current_user.id
        ).first_or_404()
    return render_template("builder.html", resume=resume)


# ==================== API: GENERATE RESUME ====================

@app.route("/api/generate", methods=["POST"])
@login_required
def generate_resume():
    """Generate AI-enhanced resume content."""
    data = request.get_json()

    name = data.get("full_name", "")
    job_title = data.get("job_title", "")
    experience = data.get("experience", "")
    skills = data.get("skills", "")
    projects = data.get("projects", "")
    template = data.get("template", "modern")

    try:
        # Generate AI content
        ai_summary = generate_summary(name, job_title, experience, skills)
        ai_skills = enhance_skills(skills, job_title)
        ai_experience = enhance_experience(experience, job_title)
        ai_projects = enhance_projects(projects, job_title) if projects else ""

        resume_data = {
            "full_name": name,
            "email": data.get("email", ""),
            "phone": data.get("phone", ""),
            "location": data.get("location", ""),
            "linkedin": data.get("linkedin", ""),
            "website": data.get("website", ""),
            "job_title": job_title,
            "summary": ai_summary or "",
            "experience": ai_experience or experience,
            "education": data.get("education", ""),
            "skills": ai_skills or skills,
            "projects": ai_projects or projects,
            "certifications": data.get("certifications", ""),
            "languages": data.get("languages", ""),
            "template": template,
        }

        return jsonify({"success": True, "resume": resume_data})

    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500


# ==================== API: SAVE RESUME ====================

@app.route("/api/resume/save", methods=["POST"])
@login_required
def save_resume():
    """Save resume to database."""
    data = request.get_json()

    # Check resume limit
    count = Resume.query.filter_by(user_id=current_user.id).count()
    resume_id = data.get("resume_id")

    if not resume_id and count >= Config.MAX_RESUMES_PER_USER:
        return jsonify({
            "success": False,
            "error": f"Maximum {Config.MAX_RESUMES_PER_USER} resumes allowed."
        }), 400

    try:
        if resume_id:
            # Update existing resume
            resume = Resume.query.filter_by(
                id=resume_id, user_id=current_user.id
            ).first()
            if not resume:
                return jsonify({"success": False, "error": "Resume not found."}), 404
        else:
            # Create new resume
            resume = Resume(user_id=current_user.id)

        # Update fields
        resume.title = data.get("title", "Untitled Resume")
        resume.template = data.get("template", "modern")
        resume.full_name = data.get("full_name", "")
        resume.email = data.get("email", "")
        resume.phone = data.get("phone", "")
        resume.location = data.get("location", "")
        resume.linkedin = data.get("linkedin", "")
        resume.website = data.get("website", "")
        resume.job_title = data.get("job_title", "")
        resume.summary = data.get("original_summary", "")
        resume.experience = data.get("original_experience", "")
        resume.education = data.get("education", "")
        resume.skills = data.get("original_skills", "")
        resume.projects = data.get("original_projects", "")
        resume.certifications = data.get("certifications", "")
        resume.languages = data.get("languages", "")

        # AI enhanced content
        resume.ai_summary = data.get("summary", "")
        resume.ai_skills = data.get("skills", "")
        resume.ai_experience = data.get("experience", "")
        resume.ai_projects = data.get("projects", "")

        db.session.add(resume)
        db.session.commit()

        return jsonify({
            "success": True,
            "message": "Resume saved!",
            "resume_id": resume.id
        })

    except Exception as e:
        db.session.rollback()
        return jsonify({"success": False, "error": str(e)}), 500


# ==================== API: GET RESUME ====================

@app.route("/api/resume/<int:resume_id>")
@login_required
def get_resume(resume_id):
    """Get a saved resume."""
    resume = Resume.query.filter_by(
        id=resume_id, user_id=current_user.id
    ).first_or_404()
    return jsonify({"success": True, "resume": resume.to_dict()})


# ==================== API: DELETE RESUME ====================

@app.route("/api/resume/<int:resume_id>", methods=["DELETE"])
@login_required
def delete_resume(resume_id):
    """Delete a resume."""
    resume = Resume.query.filter_by(
        id=resume_id, user_id=current_user.id
    ).first_or_404()

    try:
        db.session.delete(resume)
        db.session.commit()
        return jsonify({"success": True, "message": "Resume deleted."})
    except Exception as e:
        db.session.rollback()
        return jsonify({"success": False, "error": str(e)}), 500


# ==================== API: GET TIPS ====================

@app.route("/api/tips", methods=["POST"])
@login_required
def get_tips():
    """Get AI resume improvement tips."""
    data = request.get_json()
    tips = get_resume_tips(
        data.get("job_title", ""),
        data.get("experience", "")
    )
    return jsonify({"success": True, "tips": tips})


# ==================== API: COVER LETTER ====================

@app.route("/api/cover-letter", methods=["POST"])
@login_required
def cover_letter():
    """Generate AI cover letter."""
    data = request.get_json()
    letter = generate_cover_letter(
        data.get("full_name", ""),
        data.get("job_title", ""),
        data.get("company", ""),
        data.get("experience", ""),
        data.get("skills", "")
    )
    return jsonify({"success": True, "cover_letter": letter})


# ==================== PREVIEW ====================

@app.route("/preview/<int:resume_id>")
@login_required
def preview(resume_id):
    """Preview a saved resume."""
    resume = Resume.query.filter_by(
        id=resume_id, user_id=current_user.id
    ).first_or_404()
    return render_template("preview.html", resume=resume)


# ==================== RUN ====================

if __name__ == "__main__":
    app.run(debug=True, port=5000)