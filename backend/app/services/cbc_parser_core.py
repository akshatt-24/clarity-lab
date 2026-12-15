import pdfplumber

from backend.app.services.biomarker_parser import parse_biomarker_row


def extract_text(pdf_path) -> str:
    pages = []
    with pdfplumber.open(pdf_path) as pdf:
        for page in pdf.pages:
            text = page.extract_text()
            if text:
                pages.append(text)
    return "\n".join(pages)


def extract_from_text(text: str):
    rows = (line for line in text.split("\n") if any(c.isdigit() for c in line))
    return [b for b in (parse_biomarker_row(r) for r in rows) if b]
