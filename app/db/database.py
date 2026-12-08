from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, sessionmaker

from app.core.config import settings

# Build the PostgreSQL connection URL.
DATABASE_URL = (
    f"postgresql+psycopg://{settings.POSTGRES_USER}:"
    f"{settings.POSTGRES_PASSWORD}@"
    f"{settings.DB_HOST}:{settings.DB_PORT}/"
    f"{settings.POSTGRES_DB}"
)


# Create the SQLAlchemy database engine.
engine = create_engine(
    DATABASE_URL,
    pool_pre_ping=True,
)


# Create a factory for database sessions.
SessionLocal = sessionmaker(
    bind=engine,
    autoflush=False,
    autocommit=False,
)


# Base class for SQLAlchemy models.
class Base(DeclarativeBase):
    pass


# Database session dependency for FastAPI endpoints.
def get_db():
    db = SessionLocal()

    try:
        yield db
    finally:
        db.close()
