from unittest.mock import MagicMock, patch

from app.db.database import get_db


def test_get_db_creates_and_closes_session():
    mock_session = MagicMock()

    with patch(
        "app.db.database.SessionLocal",
        return_value=mock_session,
    ):
        db_generator = get_db()

        # The dependency should yield the database session.
        db = next(db_generator)

        assert db is mock_session

        # Closing the generator executes the finally block.
        db_generator.close()

        mock_session.close.assert_called_once()
