import pytest
from fastapi.testclient import TestClient
from sqlalchemy import URL, create_engine, func, select
from sqlalchemy.orm import Session

from app.core.config import settings
from app.db.database import Base, get_db
from app.main import app
from app.models.task import Task  # Ensure model metadata is registered

# Build a dedicated connection URL for automated tests.
TEST_DATABASE_URL = URL.create(
    drivername="postgresql+psycopg",
    username=settings.POSTGRES_USER,
    password=settings.POSTGRES_PASSWORD,
    host=settings.DB_HOST,
    port=settings.DB_PORT,
    database="opsboard_test",
)


# Safety check: never allow tests to use the development database.
if TEST_DATABASE_URL.database != "opsboard_test":
    raise RuntimeError("Tests must use the dedicated opsboard_test database.")


# Create a separate SQLAlchemy engine for testing.
@pytest.fixture(scope="session")
def test_engine():
    engine = create_engine(
        TEST_DATABASE_URL,
        pool_pre_ping=True,
    )

    # Create tables only inside opsboard_test.
    Base.metadata.create_all(bind=engine)

    yield engine

    # Remove test tables after the test session finishes.
    Base.metadata.drop_all(bind=engine)

    engine.dispose()


# Provide an isolated database session for each test.


@pytest.fixture
def db_session(test_engine):
    # Record the number of tasks before this test starts.
    with test_engine.connect() as verification_connection:
        initial_task_count = verification_connection.execute(
            select(func.count()).select_from(Task)
        ).scalar_one()

    connection = test_engine.connect()
    transaction = connection.begin()

    session = Session(
        bind=connection,
        join_transaction_mode="create_savepoint",
    )

    try:
        yield session
    finally:
        session.close()

        # Roll back everything performed by this test.
        transaction.rollback()
        connection.close()

        # Verify that rollback restored the original task count.
        with test_engine.connect() as verification_connection:
            final_task_count = verification_connection.execute(
                select(func.count()).select_from(Task)
            ).scalar_one()

        assert final_task_count == initial_task_count, (
            "Database rollback failed: "
            f"expected {initial_task_count} tasks, "
            f"found {final_task_count} tasks."
        )


# Provide an HTTP client with the test database dependency.
@pytest.fixture
def client(db_session):
    def override_get_db():
        yield db_session

    app.dependency_overrides[get_db] = override_get_db

    try:
        with TestClient(app) as test_client:
            yield test_client
    finally:
        app.dependency_overrides.clear()
