from pypdf import PdfReader
from docx import Document as DocxDocument


def extract_pdf_text(file) -> str:
    reader = PdfReader(file)
    text = ""
    for page in reader.pages:
        text += page.extract_text() + "\n"
    return text


def extract_docx_text(file) -> str:
    doc = DocxDocument(file)
    return "\n".join(p.text for p in doc.paragraphs)


def extract_text(file, filename: str) -> str:
    if filename.lower().endswith('.pdf'):
        return extract_pdf_text(file)
    elif filename.lower().endswith('.docx'):
        return extract_docx_text(file)
    else:
        raise ValueError(f"Unsupported file type: {filename}")