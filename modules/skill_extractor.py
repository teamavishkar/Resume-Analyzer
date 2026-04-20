"""Rule-based skill extraction using a predefined keyword list."""

import re

from data.skills_list import SKILLS


def get_predefined_skills():
    """Return the full predefined skill list."""
    return SKILLS


def extract_skills(cleaned_text):
    """Find skills present in the resume text using simple keyword matching."""
    detected_skills = []

    for skill in get_predefined_skills():
        pattern = rf"(?<!\w){re.escape(skill.lower())}(?!\w)"
        if re.search(pattern, cleaned_text):
            detected_skills.append(skill)

    return sorted(set(detected_skills))
