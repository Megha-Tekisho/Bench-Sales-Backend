import docx
import PyPDF2


def extract_text_from_pdf(file_path):
    text = ""
    with open(file_path, "rb") as file:
        reader = PyPDF2.PdfReader(file)
        for page in reader.pages:
            page_text = page.extract_text()
            if page_text:
                text += page_text + " "
    return text.strip()


def extract_text_from_docx(file_path):
    doc = docx.Document(file_path)
    return " ".join(para.text for para in doc.paragraphs if para.text).strip()


def extract_text_from_txt(file_path):
    with open(file_path, "r", encoding="utf-8", errors="ignore") as file:
        return file.read().strip()


def extract_text(file_path):
    """Extract plain text from PDF, DOCX, or TXT files."""
    path_lower = file_path.lower()

    if path_lower.endswith(".pdf"):
        return extract_text_from_pdf(file_path)
    if path_lower.endswith(".docx"):
        return extract_text_from_docx(file_path)
    if path_lower.endswith(".txt"):
        return extract_text_from_txt(file_path)

    raise ValueError("Unsupported file format. Use PDF, DOCX, or TXT.")
