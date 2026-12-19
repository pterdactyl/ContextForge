from app.database.models import Document

from uuid import uuid4

def test_upload_document(client, db_session):
    response = client.post(
        "/documents/upload",
        files={
            "file": (
                "example.txt",
                b"Python is a programming language.",
                "text/plain"
            )
        }
    )

    assert response.status_code == 200

    data = response.json()

    assert data["filename"] == "example.txt"
    assert data["status"] == "processed"
    assert data["chunk_created"] >= 1

    document = db_session.get(
        Document,
        data["document_id"]
    )

    assert document is not None

def test_list_and_delete_document(client, db_session):
    # Create a document directly in the test database
    document = Document(
        filename="delete_test.txt",
        content_type="text/plain"
    )

    db_session.add(document)
    db_session.commit()
    db_session.refresh(document)

    document_id = document.id

    # Test GET /documents
    response = client.get("/documents")

    assert response.status_code == 200

    documents = response.json()

    assert any(
        doc["id"] == str(document_id)
        for doc in documents
    )

    # Test DELETE /documents/{document_id}
    response = client.delete(
        f"/documents/{document_id}"
    )

    assert response.status_code == 200
    assert response.json() == {
        "message": "Document deleted successfully"
    }

    # Verify deletion in PostgreSQL
    db_session.expire_all()

    deleted_document = db_session.get(
        Document,
        document_id
    )

    assert deleted_document is None

def test_upload_unsupported_file(client):
    response = client.post(
        "/documents/upload",
        files={
            "file": (
                "test.docx",
                b"Invalid document",
                "application/vnd.openxmlformats-officedocument.wordprocessingml.document"
            )
        }
    )

    assert response.status_code == 400


def test_upload_empty_file(client):
    response = client.post(
        "/documents/upload",
        files={
            "file": (
                "empty.txt",
                b"",
                "text/plain"
            )
        }
    )

    assert response.status_code == 400


def test_delete_nonexistent_document(client):
    response = client.delete(
        f"/documents/{uuid4()}"
    )

    assert response.status_code == 404
