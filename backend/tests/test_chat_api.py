from uuid import uuid4
from unittest.mock import patch


def test_search_empty_query(client):
    response = client.post(
        "/documents/search",
        json={"query": "", "top_k": 5}
    )
    assert response.status_code == 400


def test_search_invalid_top_k(client):
    response = client.post(
        "/documents/search",
        json={"query": "Python", "top_k": 0}
    )
    assert response.status_code == 400


def test_chat_nonexistent_conversation(client):
    response = client.post(
        "/chat/ask",
        json={
            "query": "What is Python?",
            "conversation_id": str(uuid4())
        }
    )
    assert response.status_code == 404


def test_chat_success(client):
    with (
        patch(
            "app.main.rewrite_query",
            return_value="What is Python?"
        ),
        patch(
            "app.main.hybrid_search",
            return_value=[]
        ),
        patch(
            "app.main.rerank_chunks",
            return_value=[]
        ),
        patch(
            "app.main.generate_answer",
            return_value="Python is a programming language."
        )
    ):
        response = client.post(
            "/chat/ask",
            json={"query": "What is Python?"}
        )

    assert response.status_code == 200

    data = response.json()

    assert data["answer"] == "Python is a programming language."
    assert data["sources"] == []
    assert data["conversation_id"] is not None
