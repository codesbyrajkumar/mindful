import pytest
from tokenizers import Tokenizer
from tokenizers.models import WordLevel
from tokenizers.pre_tokenizers import Whitespace

from backend.ingestion.chunker import chunk_sections
from backend.schemas import ParsedSection


@pytest.fixture
def tokenizer():
    vocabulary = {"[UNK]": 0, "word": 1}

    instance = Tokenizer(
        WordLevel(
            vocabulary,
            unk_token="[UNK]",
        )
    )

    instance.pre_tokenizer = Whitespace()

    return instance


def test_chunk_size(tokenizer):
    sections = [ParsedSection(content=" ".join(["word"] * 500))]

    chunks = chunk_sections(
        "document-1",
        sections,
        tokenizer,
        chunk_size=220,
        overlap=40,
    )

    assert len(chunks) == 3

    assert all(chunk.metadata["token_count"] <= 220 for chunk in chunks)


def test_page_preservation(tokenizer):
    sections = [
        ParsedSection(
            content="word word word",
            page_number=7,
        )
    ]

    chunks = chunk_sections(
        "document-1",
        sections,
        tokenizer,
    )

    assert chunks[0].page_number == 7


def test_invalid_overlap(tokenizer):
    with pytest.raises(ValueError):
        chunk_sections(
            "document-1",
            [],
            tokenizer,
            chunk_size=100,
            overlap=100,
        )


def test_chunk_order(tokenizer):
    sections = [ParsedSection(content=" ".join(["word"] * 500))]

    chunks = chunk_sections(
        "document-1",
        sections,
        tokenizer,
    )

    assert [chunk.chunk_index for chunk in chunks] == [0, 1, 2]


def test_chunk_overlap(tokenizer):
    sections = [ParsedSection(content=" ".join(["word"] * 500))]

    chunks = chunk_sections(
        "document-1",
        sections,
        tokenizer,
    )

    assert chunks[1].metadata["char_start"] < (chunks[0].metadata["char_end"])


def test_padding_tokens_ignored(tokenizer):
    tokenizer.enable_padding(length=128)

    chunks = chunk_sections(
        "document-1",
        [ParsedSection(content="word word word")],
        tokenizer,
    )

    assert len(chunks) == 1
    assert chunks[0].content == "word word word"
    assert chunks[0].metadata["token_count"] == 3


def test_padding_only_input(tokenizer):
    tokenizer.enable_padding(length=128)

    chunks = chunk_sections(
        "document-1",
        [ParsedSection(content="   ")],
        tokenizer,
    )

    assert chunks == []
