# Resume Analyzer

A beginner-friendly Flask backend for analyzing PDF resumes with simple ATS-style rules.

## Features

- Upload a resume in PDF format
- Extract text with PyPDF2
- Preprocess text with NLTK
- Detect skills from a predefined list
- Match resume skills to a job role
- Calculate a score out of 10
- Return suggestions for improvement

## Run the project

```bash
pip install -r requirements.txt
python app.py
```

## API

`POST /analyze`

Form-data fields:

- `resume`: PDF file
- `job_role`: job role name such as `Data Scientist`
