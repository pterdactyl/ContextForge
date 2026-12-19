from app.services.conversation_service import (
    create_conversation,
    save_message,
    get_conversation_history,
)

from sqlalchemy import select
from app.database.models import Conversation

def test_conversation_service(db_session):
    conversation = create_conversation(db_session)

    save_message(
        db_session,
        conversation.id,
        "user",
        "What database does ContextForge use?"
    )

    save_message(
        db_session,
        conversation.id,
        "assistant",
        "ContextForge uses PostgreSQL."
    )

    history = get_conversation_history(
        db_session,
        conversation.id
    )

    assert len(history) == 2
    assert history[0]["role"] == "user"
    assert history[1]["role"] == "assistant"

def test_conversation_rollback(db_session):
    conversation = create_conversation(db_session)
    conversation_id = conversation.id

    db_session.commit()

    result = db_session.get(Conversation, conversation_id)

    assert result is not None
