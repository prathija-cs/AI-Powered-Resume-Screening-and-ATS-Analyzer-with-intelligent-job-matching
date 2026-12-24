# ============================================================
# AI FEATURES MODULE
# ============================================================
# This file contains the 5 new AI features:
#
# 1. Skill Gap Analysis
# 2. AI-Based Job Matching
# 3. Skill Recommendations
# 4. AI Resume Suggestions
# 5. Interview Question Generation
#
# This module is independent from ats_scorer.py
# ============================================================

from utils.semantic_matcher import calculate_semantic_similarity


# ============================================================
# COMMON SKILLS
# ============================================================

COMMON_SKILLS = [
    "python",
    "java",
    "c",
    "c++",
    "c#",
    "javascript",
    "typescript",
    "html",
    "css",
    "react",
    "angular",
    "node.js",
    "flask",
    "django",
    "spring",
    "sql",
    "mysql",
    "postgresql",
    "sqlite",
    "mongodb",
    "oracle",
    "git",
    "github",
    "docker",
    "kubernetes",
    "aws",
    "azure",
    "machine learning",
    "deep learning",
    "data science",
    "data analysis",
    "pandas",
    "numpy",
    "scikit-learn",
    "tensorflow",
    "pytorch",
    "power bi",
    "tableau",
    "excel",
    "communication",
    "teamwork",
    "leadership",
    "problem solving",
    "debugging",
    "testing",
    "web development",
    "rest api",
    "api",
]


# ============================================================
# 1. SKILL EXTRACTION
# ============================================================

def extract_skills(text):
    """
    Extract known skills from resume or job description.
    """

    if not text:
        return []

    text = text.lower()

    found_skills = []

    for skill in COMMON_SKILLS:

        if skill.lower() in text:
            found_skills.append(skill)

    return sorted(set(found_skills))


# ============================================================
# 2. SKILL GAP ANALYSIS
# ============================================================

def skill_gap_analysis(resume_text, job_description):
    """
    Compare resume skills with job-required skills.
    """

    resume_skills = extract_skills(resume_text)

    job_skills = extract_skills(job_description)

    matched_skills = [
        skill for skill in job_skills
        if skill in resume_skills
    ]

    missing_skills = [
        skill for skill in job_skills
        if skill not in resume_skills
    ]

    if len(job_skills) > 0:

        matching_percentage = (
            len(matched_skills) / len(job_skills)
        ) * 100

    else:

        matching_percentage = 0

    return {
        "resume_skills": resume_skills,
        "job_skills": job_skills,
        "matched_skills": matched_skills,
        "missing_skills": missing_skills,
        "matching_percentage": round(
            matching_percentage,
            2
        )
    }


# ============================================================
# 3. AI-BASED JOB MATCHING
# ============================================================

def job_matching(resume_text, job_descriptions):
    """
    Compare one resume with multiple job descriptions
    using Sentence-BERT semantic similarity and skill matching.
    """

    results = []

    resume_skills = extract_skills(resume_text)

    for job in job_descriptions:

        title = job.get(
            "title",
            "Unknown Job"
        )

        description = job.get(
            "description",
            ""
        )

        job_skills = extract_skills(description)

        matched_skills = [
            skill
            for skill in job_skills
            if skill in resume_skills
        ]

        if len(job_skills) > 0:

            skill_match = (
                len(matched_skills)
                / len(job_skills)
            ) * 100

        else:

            skill_match = 0

        # Sentence-BERT semantic similarity
        semantic_similarity = calculate_semantic_similarity(
            resume_text,
            description
        )

        # Combined score
        match_score = (
            semantic_similarity * 0.60
            +
            skill_match * 0.40
        )

        results.append({
            "title": title,
            "match_score": round(
                match_score,
                2
            ),
            "semantic_similarity": round(
                semantic_similarity,
                2
            ),
            "skill_match": round(
                skill_match,
                2
            ),
            "matched_skills": matched_skills
        })

    # Highest score first

    results.sort(
        key=lambda x: x["match_score"],
        reverse=True
    )

    return results


# ============================================================
# 4. SKILL RECOMMENDATIONS
# ============================================================

def skill_recommendations(
    resume_text,
    job_description
):
    """
    Recommend missing skills from the job description.
    """

    analysis = skill_gap_analysis(
        resume_text,
        job_description
    )

    missing_skills = analysis[
        "missing_skills"
    ]

    recommendations = []

    for skill in missing_skills:

        recommendations.append({
            "skill": skill,
            "message": (
                f"Consider learning or highlighting "
                f"{skill} to better match the job requirements."
            )
        })

    return recommendations


# ============================================================
# 5. AI RESUME SUGGESTIONS
# ============================================================

def resume_suggestions(
    resume_text,
    job_description
):
    """
    Generate resume improvement suggestions
    based on missing skills and semantic similarity.
    """

    analysis = skill_gap_analysis(
        resume_text,
        job_description
    )

    missing_skills = analysis[
        "missing_skills"
    ]

    suggestions = []

    # Missing skills

    if missing_skills:

        skills_text = ", ".join(
            missing_skills
        )

        suggestions.append(
            "Consider adding relevant experience "
            f"with these skills: {skills_text}."
        )

    # Communication

    if "communication" in missing_skills:

        suggestions.append(
            "Add communication, presentation, "
            "or interpersonal experience if applicable."
        )

    # Problem solving

    if "problem solving" in missing_skills:

        suggestions.append(
            "Highlight examples of debugging, "
            "troubleshooting, analytical thinking, "
            "or solving technical problems."
        )

    # Teamwork

    if "teamwork" in missing_skills:

        suggestions.append(
            "Mention team projects, collaboration, "
            "or group development experience."
        )

    # Semantic similarity

    semantic_score = calculate_semantic_similarity(
        resume_text,
        job_description
    )

    if semantic_score >= 80:

        suggestions.append(
            "Excellent! Your resume has a strong "
            "semantic match with this job description."
        )

    elif semantic_score >= 60:

        suggestions.append(
            "Your resume has a good match. "
            "Consider adding more job-specific "
            "keywords and achievements."
        )

    else:

        suggestions.append(
            "Your resume has a lower semantic match. "
            "Consider tailoring your summary, skills, "
            "and project descriptions to this job."
        )

    return suggestions


# ============================================================
# 6. INTERVIEW QUESTION GENERATION
# ============================================================

def generate_interview_questions(
    job_title,
    job_description
):
    """
    Generate interview questions based on
    the job title and required skills.
    """

    skills = extract_skills(
        job_description
    )

    questions = []

    # General questions

    questions.append(
        f"Tell me about yourself and why "
        f"you are interested in the {job_title} role."
    )

    questions.append(
        f"Why do you think you are a good fit "
        f"for the {job_title} position?"
    )

    # Skill-specific questions

    for skill in skills:

        if skill == "python":

            questions.append(
                "Explain the difference between "
                "a list, tuple, set, and dictionary in Python."
            )

        elif skill == "sql":

            questions.append(
                "What is the difference between "
                "INNER JOIN, LEFT JOIN, and RIGHT JOIN in SQL?"
            )

        elif skill == "flask":

            questions.append(
                "What is Flask and how would you "
                "build a REST API using Flask?"
            )

        elif skill == "java":

            questions.append(
                "Explain the main principles of "
                "Object-Oriented Programming in Java."
            )

        elif skill == "javascript":

            questions.append(
                "What is the difference between "
                "var, let, and const in JavaScript?"
            )

        elif skill == "html":

            questions.append(
                "What is semantic HTML and why is it important?"
            )

        elif skill == "css":

            questions.append(
                "Explain the difference between "
                "Flexbox and CSS Grid."
            )

        elif skill == "git":

            questions.append(
                "What is Git and how do you use "
                "Git in a software development project?"
            )

        elif skill == "machine learning":

            questions.append(
                "Explain the difference between "
                "supervised and unsupervised learning."
            )

        elif skill == "data analysis":

            questions.append(
                "Explain how you would clean and "
                "analyze a real-world dataset."
            )

        elif skill == "pandas":

            questions.append(
                "What is Pandas and how is it used "
                "for data analysis?"
            )

        elif skill == "numpy":

            questions.append(
                "What is NumPy and why is it useful "
                "in data science?"
            )

        elif skill == "mongodb":

            questions.append(
                "What is MongoDB and how does it "
                "differ from a relational database?"
            )

        elif skill == "mysql":

            questions.append(
                "How would you optimize a slow "
                "MySQL query?"
            )

        elif skill == "docker":

            questions.append(
                "What is Docker and why is it useful "
                "for deploying applications?"
            )

        elif skill == "aws":

            questions.append(
                "What AWS services have you used "
                "and what were they used for?"
            )

        elif skill == "communication":

            questions.append(
                "Describe a situation where you had "
                "to communicate a technical concept "
                "to a non-technical person."
            )

        elif skill == "teamwork":

            questions.append(
                "Describe a project where you worked "
                "as part of a team."
            )

        elif skill == "problem solving":

            questions.append(
                "Tell me about a difficult technical "
                "problem you solved and how you approached it."
            )

    # Remove duplicate questions

    questions = list(
        dict.fromkeys(questions)
    )

    return questions