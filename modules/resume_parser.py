"""PDF text extraction utilities."""

from PyPDF2 import PdfReader


def extract_text_from_pdf(pdf_file):
    """Extract all readable text from an uploaded PDF file."""
    pdf_file.seek(0)
    reader = PdfReader(pdf_file)
    extracted_pages = []

    for page in reader.pages:
        page_text = page.extract_text() or ""
        extracted_pages.append(page_text)

    return "\n".join(extracted_pages).strip()
