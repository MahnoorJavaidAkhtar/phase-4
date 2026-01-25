"""Database connection configuration using SQLModel."""
from sqlmodel import create_engine, Session
from sqlalchemy.pool import StaticPool, NullPool
from pydantic_settings import BaseSettings
import os
from dotenv import load_dotenv
import logging

load_dotenv()

logger = logging.getLogger(__name__)


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    database_url: str = ""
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
DATABASE_URL = settings.database_url or os.getenv("DATABASE_URL", "")

if not DATABASE_URL:
    logger.error("DATABASE_URL environment variable is not set")
    raise ValueError("DATABASE_URL environment variable is not set. Please set it in Vercel environment variables.")

# Convert postgresql:// to postgresql+psycopg:// for psycopg3 support
if DATABASE_URL.startswith("postgresql://"):
    DATABASE_URL = DATABASE_URL.replace("postgresql://", "postgresql+psycopg://")

# Create engine with serverless-optimized connection pooling
# For Vercel serverless, use minimal pooling to avoid connection exhaustion
is_serverless = os.getenv("VERCEL", "0") == "1"

try:
    if is_serverless:
        # Serverless: Use NullPool to create fresh connections per request
        logger.info("Creating database engine for serverless environment")
        engine = create_engine(
            DATABASE_URL,
            echo=False,  # Disable echo in production
            pool_pre_ping=True,
            poolclass=NullPool,  # No connection pooling for serverless
            connect_args={"connect_timeout": 10}
        )
    else:
        # Local development: Use connection pooling
        logger.info("Creating database engine for local development")
        engine = create_engine(
            DATABASE_URL,
            echo=True if settings.environment == "development" else False,
            pool_pre_ping=True,
            pool_size=5,
            max_overflow=10,
        )
    logger.info("Database engine created successfully")
except Exception as e:
    logger.error(f"Failed to create database engine: {str(e)}")
    raise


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
