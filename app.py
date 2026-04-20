"""Main Flask application for the Resume Analyzer API."""

import os

from flask import Flask, jsonify, render_template, request

from modules.job_matcher import match_job_role
from modules.nlp_processor import preprocess_text
from modules.resume_parser import extract_text_from_pdf
from modules.scoring import (
    calculate_keyword_match_score,
    calculate_score,
    check_resume_structure,
    detect_projects,
)
from modules.skill_extractor import extract_skills
from modules.suggestions import generate_suggestions


def create_app():
    """Create and configure the Flask application."""
    app = Flask(__name__)

    @app.context_processor
    def inject_asset_url():
        """Serve assets from Vercel public files in production and Flask static locally."""
        def asset_url(path):
            if os.environ.get("VERCEL"):
                return f"/{path.lstrip('/')}"
            return f"/static/{path.lstrip('/')}"

        return {"asset_url": asset_url}

    @app.route("/", methods=["GET"])
    def home():
        """Render the browser-based upload interface."""
        return render_template("index.html")

    @app.route("/health", methods=["GET"])
    def health():
        """Health check endpoint."""
        return jsonify({"status": "healthy"}), 200

    @app.route("/analyze", methods=["GET", "POST"], strict_slashes=False)
    def analyze_resume():
        """Analyze an uploaded resume PDF against a selected job role."""
        if request.method == "GET":
            return jsonify({
                "message": "Use POST /analyze to upload a resume PDF and job role.",
                "required_fields": {
                    "resume": "PDF file",
                    "job_role": "String such as Data Scientist"
                },
                "example": {
                    "endpoint": "/analyze",
                    "method": "POST"
                }
            }), 200

        if "resume" not in request.files:
            return jsonify({"error": "Resume PDF file is required."}), 400

        resume_file = request.files["resume"]
        job_role = request.form.get("job_role", "").strip()

        if resume_file.filename == "":
            return jsonify({"error": "Please upload a PDF resume file."}), 400

        if not resume_file.filename.lower().endswith(".pdf"):
            return jsonify({"error": "Only PDF files are supported."}), 400

        if not job_role:
            return jsonify({"error": "Job role is required."}), 400

        try:
            raw_text = extract_text_from_pdf(resume_file)
        except Exception as error:
            return jsonify({"error": f"Could not read PDF: {error}"}), 400

        if not raw_text.strip():
            return jsonify({"error": "No readable text found in the uploaded PDF."}), 400

        processed_data = preprocess_text(raw_text)
        extracted_skills = extract_skills(processed_data["cleaned_text"])
        match_data = match_job_role(extracted_skills, job_role)

        if match_data["total_required_skills"] == 0:
            return jsonify({"error": "Selected job role is not supported."}), 400

        project_data = detect_projects(raw_text)
        structure_data = check_resume_structure(raw_text)
        keyword_data = calculate_keyword_match_score(
            processed_data["cleaned_text"],
            match_data["required_skills"],
        )
        score_data = calculate_score(
            match_data["match_percentage"],
            keyword_data["keyword_score"],
            project_data["has_projects"],
            structure_data["structure_score"],
        )
        suggestions = generate_suggestions(
            match_data["missing_skills"],
            project_data["has_projects"],
            score_data["final_score"],
            structure_data["found_sections"],
            match_data["matched_skills"],
        )

        response = {
            "job_role": job_role,
            "score": score_data["final_score"],
            "skills": extracted_skills,
            "total_required_skills": match_data["total_required_skills"],
            "required_skills": match_data["required_skills"],
            "matched_skills": match_data["matched_skills"],
            "missing_skills": match_data["missing_skills"],
            "match_percentage": match_data["match_percentage"],
            "suggestions": suggestions,
        }

        return jsonify(response), 200

    @app.errorhandler(404)
    def page_not_found(error):
        """Return a helpful response for unknown URLs."""
        return jsonify({
            "error": "URL not found.",
            "available_routes": ["/", "/health", "/analyze"],
        }), 404

    return app


app = create_app()


if __name__ == "__main__":
    host = "127.0.0.1"
    port = int(os.environ.get("RESUME_ANALYZER_PORT", 5055))

    print("\nResume Analyzer is starting...")
    print(f"Open this URL in your browser: http://{host}:{port}/\n")

    app.run(host=host, port=port, debug=True, use_reloader=False)
