"""Suggestion generation utilities."""


def generate_suggestions(missing_skills, has_projects, score, found_sections, matched_skills):
    """Generate simple improvement suggestions based on analysis results."""
    suggestions = []

    if missing_skills:
        suggestions.append(
            f"Consider adding these relevant skills if you have them: {', '.join(missing_skills)}."
        )

    if not matched_skills:
        suggestions.append("Your resume is not showing strong role-specific skills yet. Tailor it for the selected job.")

    if not has_projects:
        suggestions.append("Add project details to show practical experience.")

    if "skills" not in found_sections:
        suggestions.append("Add a dedicated Skills section so recruiters can scan your profile quickly.")

    if "experience" not in found_sections:
        suggestions.append("Include an Experience section to highlight internships, work, or freelance work.")

    if score <= 5:
        suggestions.append("Improve job-specific keywords and tailor the resume for the chosen role.")

    if not suggestions:
        suggestions.append("Your resume looks well aligned. Keep updating it with recent achievements.")

    return suggestions
