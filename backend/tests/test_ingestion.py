
from docx import Document
import pytest

from backend.ingestion.document_loader import (
    extract_text,
    load_document,
)
from backend.ingestion.text_chunker import chunk_text


def test_load_txt_document(tmp_path):
    file_path = tmp_path / "services.txt"
    file_path.write_text(
        "StyleJenich Fashion creates custom outfits.",
        encoding="utf-8",
    )

    result = load_document(file_path)

    assert result["source"] == "services.txt"
    assert result["file_type"] == "txt"
    assert "custom outfits" in result["text"]


def test_load_docx_document(tmp_path):
    file_path = tmp_path / "services.docx"

    document = Document()
    document.add_paragraph(
        "StyleJenich Fashion creates custom outfits."
    )
    document.save(file_path)

    text = extract_text(file_path)

    assert "custom outfits" in text


def test_load_pdf_document(tmp_path):
    from pypdf import PdfWriter

    file_path = tmp_path / "services.pdf"

    writer = PdfWriter()
    writer.add_blank_page(width=300, height=300)

    with file_path.open("wb") as file:
        writer.write(file)

    with pytest.raises(ValueError, match="No readable text"):
        extract_text(file_path)

def test_extract_text_from_pdf_with_content(tmp_path):
    from pypdf import PdfWriter
    from pypdf.generic import (
        DecodedStreamObject,
        DictionaryObject,
        NameObject,
    )

    file_path = tmp_path / "fashion_services.pdf"

    writer = PdfWriter()
    page = writer.add_blank_page(width=300, height=300)

    # Define a standard Helvetica font.
    font = DictionaryObject()
    font.update({
        NameObject("/Type"): NameObject("/Font"),
        NameObject("/Subtype"): NameObject("/Type1"),
        NameObject("/BaseFont"): NameObject("/Helvetica"),
    })

    # Attach the font to the PDF page resources.
    fonts = DictionaryObject({
        NameObject("/F1"): writer._add_object(font),
    })

    resources = DictionaryObject({
        NameObject("/Font"): fonts,
    })

    page[NameObject("/Resources")] = resources

    # Add actual text content to the PDF page.
    content = DecodedStreamObject()
    content.set_data(
        b"BT /F1 12 Tf 50 200 Td "
        b"(StyleJenich Fashion creates custom outfits.) Tj ET"
    )

    page[NameObject("/Contents")] = writer._add_object(content)

    with file_path.open("wb") as file:
        writer.write(file)

    # Verify that the loader extracts the actual PDF text.
    text = extract_text(file_path)

    assert "StyleJenich Fashion" in text
    assert "custom outfits" in text


def test_unsupported_file_format(tmp_path):
    file_path = tmp_path / "services.xlsx"
    file_path.write_text("Unsupported document")

    with pytest.raises(ValueError, match="Unsupported"):
        extract_text(file_path)


def test_missing_file():
    with pytest.raises(FileNotFoundError):
        extract_text("missing_document.txt")


def test_empty_text():
    assert chunk_text("") == []


def test_text_chunking():
    text = " ".join(f"word{i}" for i in range(400))

    chunks = chunk_text(
        text,
        chunk_size=100,
        overlap=20,
    )

    assert len(chunks) == 5
    assert len(chunks[0].split()) == 100

    # The final 20 words of the first chunk
    # should appear at the beginning of the second chunk.
    assert chunks[0].split()[-20:] == chunks[1].split()[:20]


def test_invalid_chunk_settings():
    with pytest.raises(ValueError):
        chunk_text("Some text", chunk_size=0)

    with pytest.raises(ValueError):
        chunk_text("Some text", chunk_size=100, overlap=100)


from backend.ingestion.document_processor import process_document


def test_process_document_creates_chunks(tmp_path):
    file_path = tmp_path / "services.txt"

    content = " ".join(
        f"fashion{i}" for i in range(400)
    )

    file_path.write_text(content, encoding="utf-8")

    chunks = process_document(
        file_path,
        chunk_size=100,
        overlap=20,
    )

    assert len(chunks) == 5
    assert chunks[0]["chunk_id"] == "services.txt_0"
    assert chunks[0]["metadata"]["source"] == "services.txt"
    assert chunks[0]["metadata"]["file_type"] == "txt"
    assert chunks[0]["metadata"]["chunk_index"] == 0


def test_process_document_preserves_source_metadata(tmp_path):
    file_path = tmp_path / "faq.txt"

    file_path.write_text(
        "Customers can ask questions about custom fashion orders.",
        encoding="utf-8",
    )

    chunks = process_document(file_path)

    assert len(chunks) == 1
    assert "custom fashion orders" in chunks[0]["text"]
    assert chunks[0]["metadata"]["source"] == "faq.txt"
