"""Database connection configuration using SQLModel."""
from sqlmodel import create_engine, Session
from sqlalchemy.pool import StaticPool
from pydantic_settings import BaseSettings
import os
from dotenv import load_dotenv

load_dotenv()


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    database_url: str
    secret_key: str = "your-secret-key-here-change-in-production"
    algorithm: str = "HS256"
    access_token_expire_minutes: int = 30
    environment: str = "development"

    class Config:
        env_file = ".env"
        case_sensitive = False
        extra = "ignore"  # Ignore extra fields from .env


# Load settings
settings = Settings()

# Get database URL from environment
DATABASE_URL = settings.database_url

if not DATABASE_URL:
    raise ValueError("DATABASE_URL environment variable is not set")

# Convert postgresql:// to postgresql+psycopg:// for psycopg3 support
if DATABASE_URL.startswith("postgresql://"):
    DATABASE_URL = DATABASE_URL.replace("postgresql://", "postgresql+psycopg://")

# Create engine with serverless-optimized connection pooling
# For Vercel serverless, use minimal pooling to avoid connection exhaustion
is_serverless = os.getenv("VERCEL", "0") == "1"

if is_serverless:
    # Serverless: Use NullPool to create fresh connections per request
    from sqlalchemy.pool import NullPool
    engine = create_engine(
        DATABASE_URL,
        echo=False,  # Disable echo in production
        pool_pre_ping=True,
        poolclass=NullPool,  # No connection pooling for serverless
    )
else:
    # Local development: Use connection pooling
    engine = create_engine(
        DATABASE_URL,
        echo=True if settings.environment == "development" else False,
        pool_pre_ping=True,
        pool_size=5,
        max_overflow=10,
    )


def get_session():
    """Get database session for dependency injection."""
    with Session(engine) as session:
        yield session


def init_db():
    """Initialize database tables (for development/testing)."""
    from sqlmodel import SQLModel
    from src.models.task import Task
    from src.models.conversation import Conversation
    from src.models.message import Message

    SQLModel.metadata.create_all(engine)
