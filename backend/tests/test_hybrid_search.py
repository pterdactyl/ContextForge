from unittest.mock import patch

from app.database.models import Document, DocumentChunk
from app.services.retrieval_service import hybrid_search


def test_hybrid_search(db_session):
    # Create two documents
    python_doc = Document(
        filename="python.txt",
        content_type="text/plain"
    )

    cooking_doc = Document(
        filename="cooking.txt",
        content_type="text/plain"
    )

    db_session.add_all([python_doc, cooking_doc])
    db_session.flush()

    # Use controlled 384-dimensional embeddings
    python_embedding = [1.0] + [0.0] * 383
    cooking_embedding = [0.0, 1.0] + [0.0] * 382

    db_session.add_all([
        DocumentChunk(
            document_id=python_doc.id,
            chunk_index=0,
            content="Python is a programming language.",
            embedding=python_embedding
        ),
        DocumentChunk(
            document_id=cooking_doc.id,
            chunk_index=0,
            content="Cooking involves preparing food.",
            embedding=cooking_embedding
        )
    ])

    db_session.flush()

    # Mock embedding generation for predictable results
    with patch(
        "app.services.retrieval_service.generate_embeddings",
        return_value=[python_embedding]
    ):
        results = hybrid_search(
            query="Python programming",
            db=db_session,
            top_k=1
        )

    assert len(results) == 1
    assert results[0]["filename"] == "python.txt"
    assert results[0]["rrf_score"] > 0
