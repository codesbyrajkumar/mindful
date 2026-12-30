import io

import pymupdf
import pytest
from docx import Document

from backend.ingestion.parsers import parse_document
from backend.security.uploads import (
    UploadValidationError,
    validate_upload,
)


def test_valid_text():
    extension, digest = validate_upload(
        "policy.txt",
        b"Expense policy",
    )

    assert extension == ".txt"
    assert len(digest) == 64


def test_valid_csv():
    extension, _ = validate_upload(
        "revenue.csv",
        b"month,revenue\nJanuary,1000",
    )

    assert extension == ".csv"


def test_invalid_extension():
    with pytest.raises(UploadValidationError):
        validate_upload("malicious.exe", b"content")


def test_empty_file():
    with pytest.raises(UploadValidationError):
        validate_upload("empty.txt", b"")


def test_invalid_pdf():
    with pytest.raises(UploadValidationError):
        validate_upload("fake.pdf", b"invalid pdf")


def test_invalid_docx():
    with pytest.raises(UploadValidationError):
        validate_upload("fake.docx", b"invalid docx")


def test_path_traversal():
    with pytest.raises(UploadValidationError):
        validate_upload("../secret.txt", b"content")


def test_binary_text():
    with pytest.raises(UploadValidationError):
        validate_upload("binary.txt", b"abc\x00def")


def test_duplicate_hash():
    _, first = validate_upload("a.txt", b"same content")
    _, second = validate_upload("b.txt", b"same content")

    assert first == second


def test_parse_text(tmp_path):
    path = tmp_path / "sample.txt"
    path.write_text("Mindful enterprise policy")

    sections = parse_document(path)

    assert len(sections) == 1
    assert sections[0].content == "Mindful enterprise policy"


def test_parse_csv(tmp_path):
    path = tmp_path / "sample.csv"
    path.write_text("month,revenue\nJanuary,1000\nFebruary,2000")

    sections = parse_document(path)

    assert len(sections) == 2
    assert "revenue: 1000" in sections[0].content
    assert sections[0].metadata["row"] == 2


def test_parse_pdf(tmp_path):
    path = tmp_path / "sample.pdf"

    with pymupdf.open() as document:
        page = document.new_page()
        page.insert_text((72, 72), "Mindful financial report")
        document.save(path)

    sections = parse_document(path)

    assert len(sections) == 1
    assert sections[0].page_number == 1
    assert "financial report" in sections[0].content


def test_parse_docx(tmp_path):
    document = Document()
    document.add_paragraph("Enterprise expense policy")

    buffer = io.BytesIO()
    document.save(buffer)

    content = buffer.getvalue()

    validate_upload("policy.docx", content)

    path = tmp_path / "policy.docx"
    path.write_bytes(content)

    sections = parse_document(path)

    assert len(sections) == 1
    assert sections[0].metadata["paragraph"] == 1
    assert sections[0].page_number is None


def test_empty_document(tmp_path):
    path = tmp_path / "empty.txt"
    path.write_text("   ")

    with pytest.raises(ValueError):
        parse_document(path)
