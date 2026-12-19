from unittest.mock import patch

from app.database.models import Document, DocumentChunk
from app.services.ingestion_service import ingest_document

import pytest
from sqlalchemy import select, func

def test_ingest_txt_document(db_session):
    content = b"Python is a programming language used for AI."

    fake_embedding = [1.0] + [0.0] * 383

    with patch(
        "app.services.ingestion_service.generate_embeddings",
        return_value=[fake_embedding]
    ):
        document = ingest_document(
            filename="test.txt",
            content=content,
            db=db_session
        )

    # Verify document was created
    assert document.id is not None
    assert document.filename == "test.txt"
    assert document.content_type == "text/plain"

    # Verify document exists in PostgreSQL
    saved_document = db_session.get(Document, document.id)

    assert saved_document is not None

    # Verify chunks were saved
    chunks = (
        db_session.query(DocumentChunk)
        .filter(DocumentChunk.document_id == document.id)
        .all()
    )

    assert len(chunks) == 1
    assert chunks[0].chunk_index == 0
    assert chunks[0].content == content.decode("utf-8")
    assert len(chunks[0].embedding) == 384

def test_ingest_empty_document(db_session):
    with pytest.raises(
        ValueError,
        match="Document contains no extractable text"
    ):
        ingest_document(
            filename="empty.txt",
            content=b"",
            db=db_session
        )

    count = db_session.scalar(
        select(func.count()).select_from(Document)
    )

    assert count == 0


def test_ingest_unsupported_file(db_session):
    with pytest.raises(
        ValueError,
        match="Unsupported file type"
    ):
        ingest_document(
            filename="test.docx",
            content=b"Some content",
            db=db_session
        )

    count = db_session.scalar(
        select(func.count()).select_from(Document)
    )

    assert count == 0

def test_ingest_embedding_failure(db_session):
    content = b"Python is a programming language."

    with patch(
        "app.services.ingestion_service.generate_embeddings",
        side_effect=RuntimeError("Embedding model failed")
    ):
        with pytest.raises(
            RuntimeError,
            match="Embedding model failed"
        ):
            ingest_document(
                filename="failure.txt",
                content=content,
                db=db_session
            )

    # Verify no document was saved
    count = db_session.scalar(
        select(func.count()).select_from(Document)
    )

    assert count == 0
