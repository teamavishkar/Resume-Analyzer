"""Scoring logic for the resume analyzer."""

import re

PROJECT_KEYWORDS = ["project", "projects", "developed", "built", "implemented", "created"]
RESUME_SECTIONS = ["education", "skills", "experience", "projects"]


def text_contains_keyword(text, keyword):
    """Check whether a whole keyword or phrase exists in the text."""
    pattern = rf"(?<!\w){re.escape(keyword.lower())}(?!\w)"
    return bool(re.search(pattern, text.lower()))


def detect_projects(text):
    """Detect whether the resume mentions project-related work."""
    lowered_text = text.lower()
    found_keywords = [keyword for keyword in PROJECT_KEYWORDS if keyword in lowered_text]

    return {
        "has_projects": bool(found_keywords),
        "project_keywords_found": found_keywords,
    }


def check_resume_structure(text):
    """Check whether common resume sections are present."""
    lowered_text = text.lower()
    found_sections = [section for section in RESUME_SECTIONS if section in lowered_text]

    if len(found_sections) >= 3:
        structure_score = 2
    elif len(found_sections) >= 2:
        structure_score = 1
    else:
        structure_score = 0

    return {
        "structure_score": structure_score,
        "found_sections": found_sections,
    }


def calculate_keyword_match_score(cleaned_text, required_skills):
    """Score job keyword relevance out of 2 based on required skill keywords found."""
    if not required_skills:
        return {
            "keyword_score": 0,
            "keyword_match_percentage": 0.0,
        }

    found_keywords = [skill for skill in required_skills if text_contains_keyword(cleaned_text, skill)]
    keyword_match_percentage = (len(found_keywords) / len(required_skills)) * 100
    keyword_score = round((keyword_match_percentage / 100) * 2, 2)

    return {
        "keyword_score": keyword_score,
        "keyword_match_percentage": round(keyword_match_percentage, 2),
    }


def calculate_score(match_percentage, keyword_score, has_projects, structure_score):
    """Calculate the final resume score out of 10."""
    skills_score = round((match_percentage / 100) * 4, 2)
    projects_score = 2 if has_projects else 0
    final_score = skills_score + keyword_score + projects_score + structure_score

    return {
        "skills_score": skills_score,
        "keyword_score": keyword_score,
        "projects_score": projects_score,
        "structure_score": structure_score,
        "final_score": min(10, round(final_score)),
    }
