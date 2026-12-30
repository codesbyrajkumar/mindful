import csv
import io
from pathlib import Path

import pymupdf
from docx import Document

from backend.schemas import ParsedSection

MAX_SECTIONS = 10000
MAX_TEXT_LENGTH = 5_000_000


def parse_pdf(path: Path) -> list[ParsedSection]:
    sections = []

    with pymupdf.open(path) as document:
        if document.needs_pass:
            raise ValueError("Encrypted PDF is unsupported")

        if len(document) > 500:
            raise ValueError("PDF page limit exceeded")

        for index, page in enumerate(document, 1):
            text = page.get_text("text").strip()

            if text:
                sections.append(
                    ParsedSection(
                        content=text,
                        page_number=index,
                        metadata={"source_type": "pdf"},
                    )
                )

    return sections


def parse_docx(path: Path) -> list[ParsedSection]:
    document = Document(path)
    sections = []

    for index, paragraph in enumerate(document.paragraphs, 1):
        text = paragraph.text.strip()

        if text:
            sections.append(
                ParsedSection(
                    content=text,
                    metadata={
                        "source_type": "docx",
                        "paragraph": index,
                    },
                )
            )

    for index, table in enumerate(document.tables, 1):
        rows = [" | ".join(cell.text for cell in row.cells) for row in table.rows]

        text = "\n".join(rows).strip()

        if text:
            sections.append(
                ParsedSection(
                    content=text,
                    metadata={
                        "source_type": "docx",
                        "table": index,
                    },
                )
            )

    return sections


def parse_txt(path: Path) -> list[ParsedSection]:
    text = path.read_text(encoding="utf-8-sig").strip()

    return [
        ParsedSection(
            content=text,
            metadata={"source_type": "txt"},
        )
    ]


def parse_csv(path: Path) -> list[ParsedSection]:
    text = path.read_text(encoding="utf-8-sig")
    reader = csv.DictReader(io.StringIO(text))

    if not reader.fieldnames:
        raise ValueError("CSV header is missing")

    sections = []

    for index, row in enumerate(reader, 2):
        if index > MAX_SECTIONS + 1:
            raise ValueError("CSV row limit exceeded")

        content = " | ".join(f"{key}: {value}" for key, value in row.items())

        sections.append(
            ParsedSection(
                content=content,
                metadata={
                    "source_type": "csv",
                    "row": index,
                },
            )
        )

    return sections


def parse_document(path: Path) -> list[ParsedSection]:
    parsers = {
        ".pdf": parse_pdf,
        ".docx": parse_docx,
        ".txt": parse_txt,
        ".csv": parse_csv,
    }

    parser = parsers.get(path.suffix.lower())

    if parser is None:
        raise ValueError("Unsupported document format")

    sections = [section for section in parser(path) if section.content.strip()]

    if not sections:
        raise ValueError("No extractable text found")

    if len(sections) > MAX_SECTIONS:
        raise ValueError("Document section limit exceeded")

    if sum(len(s.content) for s in sections) > MAX_TEXT_LENGTH:
        raise ValueError("Extracted text limit exceeded")

    return sections
