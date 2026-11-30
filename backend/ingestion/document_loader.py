
from pathlib import Path

from docx import Document
from pypdf import PdfReader


SUPPORTED_FORMATS = {".pdf", ".txt", ".docx"}


def extract_text(file_path: str | Path) -> str:
    """
    Extract readable text from a PDF, TXT, or DOCX document.
    """

    path = Path(file_path)

    if not path.exists():
        raise FileNotFoundError(f"Document not found: {path}")

    if path.suffix.lower() not in SUPPORTED_FORMATS:
        raise ValueError(
            f"Unsupported file format: {path.suffix}. "
            "Supported formats are PDF, TXT, and DOCX."
        )

    if path.suffix.lower() == ".txt":
        text = path.read_text(encoding="utf-8-sig")

    elif path.suffix.lower() == ".pdf":
        reader = PdfReader(str(path))
        text = "\n".join(
            page.extract_text() or ""
            for page in reader.pages
        )

    else:
        document = Document(str(path))

        paragraphs = [
            paragraph.text
            for paragraph in document.paragraphs
            if paragraph.text.strip()
        ]

        table_rows = [
            " | ".join(cell.text for cell in row.cells)
            for table in document.tables
            for row in table.rows
        ]

        text = "\n".join(paragraphs + table_rows)

    text = text.strip()

    if not text:
        raise ValueError(
            f"No readable text found in document: {path.name}"
        )

    return text


def load_document(file_path: str | Path) -> dict:
    """
    Load a document and return its text and source metadata.
    """

    path = Path(file_path)
    text = extract_text(path)

    return {
        "source": path.name,
        "file_type": path.suffix.lower().replace(".", ""),
        "text": text,
    }