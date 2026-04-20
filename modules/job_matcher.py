"""Job role comparison utilities."""

from data.job_roles import JOB_ROLE_SKILLS


def normalize_skill(skill):
    """Normalize a skill string for safe comparisons."""
    return skill.strip().lower()


def get_job_role_skills(job_role):
    """Return the expected skill list for the selected job role."""
    return JOB_ROLE_SKILLS.get(normalize_skill(job_role), [])


def match_job_role(extracted_skills, job_role):
    """Compare extracted skills against job role requirements."""
    role_skills = get_job_role_skills(job_role)
    normalized_extracted_skills = {normalize_skill(skill) for skill in extracted_skills}

    # Keep the original skill labels, but remove accidental duplicates safely.
    required_skills = []
    seen_required_skills = set()

    for skill in role_skills:
        normalized_skill = normalize_skill(skill)
        if normalized_skill not in seen_required_skills:
            required_skills.append(skill)
            seen_required_skills.add(normalized_skill)

    matched_skills = [
        skill for skill in required_skills if normalize_skill(skill) in normalized_extracted_skills
    ]
    missing_skills = [
        skill for skill in required_skills if normalize_skill(skill) not in normalized_extracted_skills
    ]

    total_required_skills = len(required_skills)

    if total_required_skills > 0:
        match_percentage = round((len(matched_skills) / total_required_skills) * 100, 2)
    else:
        match_percentage = 0.0

    return {
        "required_skills": required_skills,
        "total_required_skills": total_required_skills,
        "matched_skills": matched_skills,
        "missing_skills": missing_skills,
        "match_percentage": match_percentage,
    }
