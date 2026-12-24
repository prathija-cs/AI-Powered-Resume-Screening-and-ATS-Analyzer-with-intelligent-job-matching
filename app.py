# ============================================================
# AI RESUME ATS ANALYZER
# ============================================================

import os
import sqlite3
import re

from flask import (
    Flask,
    render_template,
    request,
    redirect,
    url_for,
    session
)

from werkzeug.utils import secure_filename
from pypdf import PdfReader

from utils.ats_scorer import calculate_ats_score

from ai_features import (
    skill_gap_analysis,
    job_matching,
    skill_recommendations,
    resume_suggestions,
    generate_interview_questions
)


# ============================================================
# FLASK APPLICATION
# ============================================================

app = Flask(__name__)

print("APP LOCATION:", os.path.abspath(__file__))
print("TEMPLATE FOLDER:", app.template_folder)
print(
    "TEMPLATE PATH:",
    os.path.join(
        os.path.dirname(os.path.abspath(__file__)),
        "templates"
    )
)

app.secret_key = "ai_resume_ats_secret_key"


# ============================================================
# CONFIGURATION
# ============================================================

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

UPLOAD_FOLDER = os.path.join(
    BASE_DIR,
    "uploads"
)

DATABASE = os.path.join(
    BASE_DIR,
    "ats_analyzer.db"
)

app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER

os.makedirs(
    UPLOAD_FOLDER,
    exist_ok=True
)


# ============================================================
# DATABASE
# ============================================================

def get_db_connection():

    conn = sqlite3.connect(DATABASE)

    conn.row_factory = sqlite3.Row

    return conn


def init_db():

    conn = get_db_connection()

    conn.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL
        )
    """)

    conn.commit()

    conn.close()


init_db()


# ============================================================
# LOGIN PAGE
# ============================================================

@app.route("/", methods=["GET", "POST"])
def login():

    if request.method == "POST":

        username = request.form.get(
            "username",
            ""
        ).strip()

        password = request.form.get(
            "password",
            ""
        )

        if not username or not password:

            return render_template(
                "login.html",
                error="Please enter username and password."
            )

        conn = get_db_connection()

        user = conn.execute(
            """
            SELECT * FROM users
            WHERE username = ? AND password = ?
            """,
            (
                username,
                password
            )
        ).fetchone()

        conn.close()

        if user:

            session["username"] = username

            return redirect(
                url_for("dashboard")
            )

        return render_template(
            "login.html",
            error="Invalid username or password."
        )

    return render_template(
        "login.html"
    )


# ============================================================
# REGISTER
# ============================================================

@app.route("/register", methods=["GET", "POST"])
def register():

    if request.method == "POST":

        username = request.form.get(
            "username",
            ""
        ).strip()

        password = request.form.get(
            "password",
            ""
        )

        if not username or not password:

            return render_template(
                "register.html",
                error="Please enter username and password."
            )

        try:

            conn = get_db_connection()

            conn.execute(
                """
                INSERT INTO users (username, password)
                VALUES (?, ?)
                """,
                (
                    username,
                    password
                )
            )

            conn.commit()

            conn.close()

            return redirect(
                url_for("login")
            )

        except sqlite3.IntegrityError:

            return render_template(
                "register.html",
                error="Username already exists."
            )

    return render_template(
        "register.html"
    )


# ============================================================
# DASHBOARD
# ============================================================

@app.route("/dashboard")
def dashboard():

    if "username" not in session:

        return redirect(
            url_for("login")
        )

    return render_template(
        "dashboard.html",
        username=session["username"]
    )


# ============================================================
# UPLOAD RESUME
# ============================================================

@app.route("/upload", methods=["POST"])
def upload_resume():

    if "username" not in session:

        return redirect(
            url_for("login")
        )

    if "resume" not in request.files:

        return "No resume selected."

    file = request.files["resume"]

    if file.filename == "":

        return "No resume selected."

    if not file.filename.lower().endswith(".pdf"):

        return "Please upload a PDF file."

    filename = secure_filename(
        file.filename
    )

    filepath = os.path.join(
        app.config["UPLOAD_FOLDER"],
        filename
    )

    file.save(filepath)

    # --------------------------------------------------------
    # Read PDF
    # --------------------------------------------------------

    try:

        reader = PdfReader(filepath)

        resume_text = ""

        for page in reader.pages:

            text = page.extract_text()

            if text:

                resume_text += text + "\n"

    except Exception as e:

        return f"Error reading resume: {e}"

    # Store latest resume information
    session["resume_filename"] = filename

    return render_template(
        "upload_result.html",
        filename=filename,
        resume_text=resume_text
    )


# ============================================================
# TEXT NORMALIZATION
# ============================================================

def normalize_text(text):

    if not text:
        return ""

    text = text.lower()

    # Replace symbols with spaces
    text = re.sub(
        r"[^a-z0-9+#.\s]",
        " ",
        text
    )

    # Remove extra spaces
    text = re.sub(
        r"\s+",
        " ",
        text
    )

    return text.strip()


# ============================================================
# SKILL ALIASES
# ============================================================

SKILL_ALIASES = {

    "python": [
        "python"
    ],

    "sql": [
        "sql",
        "structured query language"
    ],

    "java": [
        "java"
    ],

    "c++": [
        "c++",
        "cpp"
    ],

    "html": [
        "html",
        "html5"
    ],

    "css": [
        "css",
        "css3"
    ],

    "javascript": [
        "javascript",
        "js"
    ],

    "flask": [
        "flask"
    ],

    "django": [
        "django"
    ],

    "react": [
        "react",
        "reactjs",
        "react js"
    ],

    "git": [
        "git",
        "version control",
        "version-control"
    ],

    "github": [
        "github"
    ],

    "sqlite": [
        "sqlite",
        "sqlite3"
    ],

    "mysql": [
        "mysql"
    ],

    "machine learning": [
        "machine learning",
        "ml",
        "machine-learning",
        "predictive modeling",
        "predictive modelling"
    ],

    "data analysis": [
        "data analysis",
        "data analyst",
        "data analytics",
        "analyzed datasets",
        "analyse datasets",
        "analyze datasets",
        "dataset analysis",
        "data cleaning",
        "data preprocessing",
        "data pre processing",
        "extract insights",
        "data insights",
        "data visualization",
        "data visualisation"
    ],

    "data science": [
        "data science",
        "data scientist",
        "data science project",
        "data science internship"
    ],

    "web development": [
        "web development",
        "web developer",
        "web application",
        "web applications",
        "website development",
        "full stack",
        "full-stack",
        "frontend",
        "front end",
        "backend",
        "back end"
    ],

    "api": [
        "api",
        "apis",
        "application programming interface"
    ],

    "rest api": [
        "rest api",
        "restful api",
        "restful apis"
    ],

    "docker": [
        "docker",
        "containerization",
        "containerisation"
    ],

    "excel": [
        "excel",
        "microsoft excel",
        "advanced excel"
    ],

    "power bi": [
        "power bi",
        "powerbi"
    ],

    "pandas": [
        "pandas"
    ],

    "numpy": [
        "numpy"
    ],

    "tableau": [
        "tableau"
    ],

    "tensorflow": [
        "tensorflow"
    ],

    "scikit-learn": [
        "scikit-learn",
        "scikit learn",
        "sklearn"
    ],

    "statistics": [
        "statistics",
        "statistical analysis",
        "statistical methods"
    ],

    "communication": [
        "communication",
        "communication skills",
        "verbal communication",
        "written communication",
        "presentation skills",
        "presentation"
    ],

    "problem solving": [
        "problem solving",
        "problem-solving",
        "problem solving skills",
        "analytical thinking",
        "analytical skills",
        "troubleshooting",
        "debugging"
    ],

    "teamwork": [
        "teamwork",
        "team work",
        "team player",
        "team collaboration",
        "collaboration",
        "worked with a team",
        "working with a team"
    ],

    "leadership": [
        "leadership",
        "leadership skills",
        "team leader",
        "led a team"
    ]
}


# ============================================================
# CHECK WHETHER A SKILL EXISTS IN TEXT
# ============================================================

def skill_exists(skill, text):

    aliases = SKILL_ALIASES.get(
        skill,
        [skill]
    )

    for alias in aliases:

        alias = normalize_text(alias)

        if alias in text:

            return True

    return False


# ============================================================
# GET LATEST RESUME
# ============================================================

def get_latest_resume():

    pdf_files = [

        file

        for file in os.listdir(
            app.config["UPLOAD_FOLDER"]
        )

        if file.lower().endswith(".pdf")

    ]

    if not pdf_files:

        return None, None, None

    filename = max(

        pdf_files,

        key=lambda file: os.path.getmtime(
            os.path.join(
                app.config["UPLOAD_FOLDER"],
                file
            )
        )

    )

    filepath = os.path.join(
        app.config["UPLOAD_FOLDER"],
        filename
    )

    try:

        reader = PdfReader(filepath)

        resume_text = ""

        for page in reader.pages:

            text = page.extract_text()

            if text:

                resume_text += text + "\n"

        return (
            filename,
            filepath,
            resume_text
        )

    except Exception as e:

        raise Exception(
            f"Error reading resume: {e}"
        )


# ============================================================
# ATS ANALYSIS + AI FEATURES
# ============================================================

@app.route("/analyze", methods=["POST"])
def analyze_resume():

    if "username" not in session:

        return redirect(
            url_for("login")
        )

    # --------------------------------------------------------
    # Get Job Description
    # --------------------------------------------------------

    job_description = request.form.get(
        "job_description",
        ""
    ).strip()

    if not job_description:

        return "Please enter a job description."

    # --------------------------------------------------------
    # Get Job Title
    # --------------------------------------------------------

    job_title = request.form.get(
        "job_title",
        "Software Developer"
    ).strip()

    if not job_title:

        job_title = "Software Developer"

    # --------------------------------------------------------
    # Save job information in session
    # --------------------------------------------------------

    session["job_description"] = job_description

    session["job_title"] = job_title

    # --------------------------------------------------------
    # Get latest resume
    # --------------------------------------------------------

    try:

        filename, filepath, resume_text = get_latest_resume()

    except Exception as e:

        return str(e)

    if not filename:

        return "Please upload your resume first."

    # --------------------------------------------------------
    # Normalize text
    # --------------------------------------------------------

    resume_lower = normalize_text(
        resume_text
    )

    job_lower = normalize_text(
        job_description
    )

    # ========================================================
    # FIND REQUIRED SKILLS
    # ========================================================

    required_skills = []

    for skill in SKILL_ALIASES:

        if skill_exists(
            skill,
            job_lower
        ):

            required_skills.append(skill)

    # ========================================================
    # FIND MATCHED SKILLS
    # ========================================================

    matched_skills = []

    for skill in required_skills:

        if skill_exists(
            skill,
            resume_lower
        ):

            matched_skills.append(skill)

    # ========================================================
    # FIND MISSING SKILLS
    # ========================================================

    missing_skills = [

        skill

        for skill in required_skills

        if skill not in matched_skills

    ]

    # ========================================================
    # ATS SCORE
    # ========================================================

    if len(required_skills) > 0:

        score = (

            len(matched_skills)

            / len(required_skills)

        ) * 100

    else:

        score = 0

    score = round(score)

    # ========================================================
    # ATS IMPROVEMENT SUGGESTIONS
    # ========================================================

    suggestions = []

    if missing_skills:

        suggestions.append(

            "Consider adding these job-related skills "
            "to your resume if you have experience with them: "
            + ", ".join(missing_skills)

        )

    # --------------------------------------------------------
    # Python
    # --------------------------------------------------------

    if (
        "python" in required_skills
        and "python" not in matched_skills
    ):

        suggestions.append(

            "Add Python projects, internships, or "
            "professional experience if applicable."

        )

    # --------------------------------------------------------
    # SQL
    # --------------------------------------------------------

    if (
        "sql" in required_skills
        and "sql" not in matched_skills
    ):

        suggestions.append(

            "Highlight SQL, database, or SQLite/MySQL "
            "experience if you have worked with them."

        )

    # --------------------------------------------------------
    # Data Analysis
    # --------------------------------------------------------

    if (
        "data analysis" in required_skills
        and "data analysis" not in matched_skills
    ):

        suggestions.append(

            "Highlight data cleaning, data preprocessing, "
            "dataset analysis, data visualization, and "
            "insights you generated."

        )

    # --------------------------------------------------------
    # Machine Learning
    # --------------------------------------------------------

    if (
        "machine learning" in required_skills
        and "machine learning" not in matched_skills
    ):

        suggestions.append(

            "Mention relevant machine learning projects, "
            "algorithms, or coursework if applicable."

        )

    # --------------------------------------------------------
    # Communication
    # --------------------------------------------------------

    if (
        "communication" in required_skills
        and "communication" not in matched_skills
    ):

        suggestions.append(

            "Add communication, presentation, or "
            "interpersonal experience if applicable."

        )

    # --------------------------------------------------------
    # Problem Solving
    # --------------------------------------------------------

    if (
        "problem solving" in required_skills
        and "problem solving" not in matched_skills
    ):

        suggestions.append(

            "Highlight examples of debugging, "
            "troubleshooting, analytical thinking, "
            "or solving technical problems."

        )

    # --------------------------------------------------------
    # Teamwork
    # --------------------------------------------------------

    if (
        "teamwork" in required_skills
        and "teamwork" not in matched_skills
    ):

        suggestions.append(

            "Mention team projects, collaboration, "
            "or working with team members if applicable."

        )

    # ========================================================
    # SCORE MESSAGE
    # ========================================================

    if score >= 80:

        suggestions.append(

            "Excellent! Your resume has a strong match "
            "with this job description."

        )

    elif score >= 60:

        suggestions.append(

            "Your resume has a good/moderate match. "
            "Adding relevant missing skills and keywords "
            "could improve your ATS score."

        )

    else:

        suggestions.append(

            "Your resume has a low match with this job. "
            "Consider tailoring your resume to the "
            "skills and requirements in the job description."

        )

    # ========================================================
    # AI FEATURE 1
    # SKILL GAP ANALYSIS
    # ========================================================

    skill_analysis = skill_gap_analysis(
        resume_text,
        job_description
    )

    # ========================================================
    # AI FEATURE 2
    # AI JOB MATCHING
    # ========================================================

    job_list = [

        {
            "title": job_title,
            "description": job_description
        }

    ]

    job_matches = job_matching(
        resume_text,
        job_list
    )

    # ========================================================
    # AI FEATURE 3
    # SKILL RECOMMENDATIONS
    # ========================================================

    recommendations = skill_recommendations(
        resume_text,
        job_description
    )

    # ========================================================
    # AI FEATURE 4
    # AI RESUME SUGGESTIONS
    # ========================================================

    ai_suggestions = resume_suggestions(
        resume_text,
        job_description
    )

    # ========================================================
    # AI FEATURE 5
    # INTERVIEW QUESTIONS
    # ========================================================

    interview_questions = generate_interview_questions(
        job_title,
        job_description
    )

    # ========================================================
    # RESULTS PAGE
    # ========================================================

    return render_template(

        "results.html",

        # ----------------------------------------------------
        # Existing ATS Results
        # ----------------------------------------------------

        score=score,

        matched_skills=matched_skills,

        missing_skills=missing_skills,

        suggestions=suggestions,

        filename=filename,

        job_description=job_description,

        # ----------------------------------------------------
        # AI Features
        # ----------------------------------------------------

        skill_analysis=skill_analysis,

        job_matches=job_matches,

        recommendations=recommendations,

        ai_suggestions=ai_suggestions,

        suggestions_ai=ai_suggestions,

        interview_questions=interview_questions,

        job_title=job_title
    )


# ============================================================
# AI FEATURES PAGE
# ============================================================

@app.route("/ai-features", methods=["GET", "POST"])
def ai_features_page():

    if "username" not in session:

        return redirect(
            url_for("login")
        )

    # ========================================================
    # GET JOB DESCRIPTION
    # ========================================================

    if request.method == "POST":

        job_description = request.form.get(
            "job_description",
            ""
        ).strip()

        job_title = request.form.get(
            "job_title",
            "Software Developer"
        ).strip()

        if not job_description:

            return "Please enter a job description."

        if not job_title:

            job_title = "Software Developer"

        session["job_description"] = job_description

        session["job_title"] = job_title

    else:

        job_description = session.get(
            "job_description",
            ""
        )

        job_title = session.get(
            "job_title",
            "Software Developer"
        )

    # ========================================================
    # CHECK JOB DESCRIPTION
    # ========================================================

    if not job_description:

        return redirect(
            url_for("dashboard")
        )

    # ========================================================
    # GET LATEST RESUME
    # ========================================================

    try:

        filename, filepath, resume_text = get_latest_resume()

    except Exception as e:

        return str(e)

    if not filename:

        return "Please upload your resume first."

    # ========================================================
    # 1. SKILL GAP ANALYSIS
    # ========================================================

    skill_analysis = skill_gap_analysis(
        resume_text,
        job_description
    )

    # ========================================================
    # 2. AI JOB MATCHING
    # ========================================================

    job_descriptions = [

        {
            "title": job_title,
            "description": job_description
        }

    ]

    job_matches = job_matching(
        resume_text,
        job_descriptions
    )

    # ========================================================
    # 3. SKILL RECOMMENDATIONS
    # ========================================================

    recommendations = skill_recommendations(
        resume_text,
        job_description
    )

    # ========================================================
    # 4. AI RESUME SUGGESTIONS
    # ========================================================

    ai_suggestions = resume_suggestions(
        resume_text,
        job_description
    )

    # ========================================================
    # 5. INTERVIEW QUESTIONS
    # ========================================================

    interview_questions = generate_interview_questions(
        job_title,
        job_description
    )

    # ========================================================
    # DISPLAY AI FEATURES
    # ========================================================

    return render_template(

        "ai_features.html",

        skill_analysis=skill_analysis,

        job_matches=job_matches,

        recommendations=recommendations,

        suggestions=ai_suggestions,

        ai_suggestions=ai_suggestions,

        interview_questions=interview_questions,

        job_title=job_title,

        filename=filename,

        job_description=job_description
    )


# ============================================================
# LOGOUT
# ============================================================

@app.route("/logout")
def logout():

    session.clear()

    return redirect(
        url_for("login")
    )


# ============================================================
# TEST PAGE
# ============================================================

@app.route("/test")
def test():

    return render_template(
        "test.html"
    )


# ============================================================
# RUN APPLICATION
# ============================================================

if __name__ == "__main__":

    app.run(
        debug=True,
        port=5000
    )