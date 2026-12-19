import os

import pytest
from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker

from app.database.connection import Base
from app.database import models

from fastapi.testclient import TestClient
from app.main import app, get_db


TEST_DATABASE_URL = os.getenv(
    "TEST_DATABASE_URL",
    "postgresql+psycopg://postgres:postgres"
    "@localhost:5434/contextforge_test"
)

if TEST_DATABASE_URL.rsplit("/", 1)[-1] != "contextforge_test":
    raise RuntimeError("Tests must use the contextforge_test database")

test_engine = create_engine(TEST_DATABASE_URL)


@pytest.fixture(scope="session", autouse=True)
def setup_test_database():
    with test_engine.begin() as connection:
        connection.execute(
            text("CREATE EXTENSION IF NOT EXISTS vector")
        )

    Base.metadata.create_all(bind=test_engine)

    yield


@pytest.fixture
def db_session(setup_test_database):
    connection = test_engine.connect()
    transaction = connection.begin()

    TestingSession = sessionmaker(
        bind=connection,
        join_transaction_mode="create_savepoint"
    )

    session = TestingSession()

    try:
        yield session
    finally:
        session.close()
        transaction.rollback()
        connection.close()

@pytest.fixture
def client(db_session):
    def override_get_db():
        yield db_session

    app.dependency_overrides[get_db] = override_get_db

    try:
        with TestClient(app) as test_client:
            yield test_client
    finally:
        app.dependency_overrides.pop(get_db, None)
