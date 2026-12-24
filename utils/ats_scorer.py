# ============================================================
# ATS SCORER
# ============================================================

def calculate_ats_score(resume_text, job_description):
    """
    Compare resume text with a job description
    using skill-based ATS matching.
    """

    resume_lower = resume_text.lower()
    job_lower = job_description.lower()

    skills = [

        "python",
        "sql",
        "java",
        "c++",

        "html",
        "css",
        "javascript",

        "flask",
        "django",
        "react",

        "git",
        "github",

        "sqlite",
        "mysql",

        "machine learning",

        "data analysis",
        "data science",

        "web development",

        "api",
        "rest api",

        "docker",

        "excel",

        "power bi",

        "pandas",
        "numpy",

        "tableau",

        "tensorflow",

        "scikit-learn",

        "statistics",

        "communication",

        "problem solving",

        "teamwork",

        "leadership"
    ]

    # --------------------------------------------------------
    # Find skills required by the job
    # --------------------------------------------------------

    required_skills = []

    for skill in skills:

        if skill in job_lower:

            required_skills.append(skill)

    # --------------------------------------------------------
    # Find skills present in resume
    # --------------------------------------------------------

    matched_skills = []

    for skill in required_skills:

        if skill in resume_lower:

            matched_skills.append(skill)

    # --------------------------------------------------------
    # Find missing skills
    # --------------------------------------------------------

    missing_skills = [

        skill
        for skill in required_skills
        if skill not in matched_skills

    ]

    # --------------------------------------------------------
    # Calculate score
    # --------------------------------------------------------

    if required_skills:

        score = (
            len(matched_skills)
            / len(required_skills)
        ) * 100

    else:

        score = 0

    score = round(score)

    # --------------------------------------------------------
    # Suggestions
    # --------------------------------------------------------

    suggestions = []

    if missing_skills:

        suggestions.append(
            "Consider adding these job-related skills "
            "to your resume if you have relevant experience: "
            + ", ".join(missing_skills)
        )

    if "python" in job_lower and "python" not in resume_lower:

        suggestions.append(
            "Add Python projects or experience if you "
            "have worked with Python."
        )

    if "sql" in job_lower and "sql" not in resume_lower:

        suggestions.append(
            "Highlight SQL, database, or data-querying "
            "experience if applicable."
        )

    if "data analysis" in job_lower and "data analysis" not in resume_lower:

        suggestions.append(
            "Highlight data analysis projects and tools "
            "such as Pandas, NumPy, Excel, or Power BI "
            "if you have used them."
        )

    if "machine learning" in job_lower and "machine learning" not in resume_lower:

        suggestions.append(
            "Mention relevant machine learning projects, "
            "coursework, or experience if applicable."
        )

    # --------------------------------------------------------
    # Overall feedback
    # --------------------------------------------------------

    if score >= 80:

        suggestions.append(
            "Your resume has a strong skill match with "
            "this job description."
        )

    elif score >= 60:

        suggestions.append(
            "Your resume has a moderate match. "
            "Adding relevant missing skills could improve "
            "your ATS score."
        )

    else:

        suggestions.append(
            "Your resume has a low skill match. "
            "Consider tailoring your resume to the "
            "requirements of this job."
        )

    return {
        "score": score,
        "matched_skills": matched_skills,
        "missing_skills": missing_skills,
        "suggestions": suggestions
    }

