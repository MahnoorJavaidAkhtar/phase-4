"""FastAPI application entry point."""
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.util import get_remote_address
from slowapi.errors import RateLimitExceeded
import os
import logging

from src.api.routes import chat
from src.api.routes import public_chat
from src.api import auth, todos
from src.middleware.security import SecurityHeadersMiddleware

# Configure logging
logging.basicConfig(
    level=os.getenv("LOG_LEVEL", "INFO"),
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)

logger = logging.getLogger(__name__)

# Initialize rate limiter
limiter = Limiter(key_func=get_remote_address, default_limits=["100/minute"])

# Create FastAPI application
app = FastAPI(
    title="Todo AI Chatbot API",
    description="AI-powered chatbot for managing todos through natural language",
    version="1.0.0"
)

# Add rate limiter to app state
app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

# Add security headers middleware
app.add_middleware(SecurityHeadersMiddleware)

# Configure CORS
cors_origins = os.getenv("CORS_ORIGINS", "http://localhost:3000").split(",")
app.add_middleware(
    CORSMiddleware,
    allow_origins=cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(auth.router, tags=["Authentication"])
app.include_router(todos.router, tags=["Todos"])
app.include_router(chat.router, prefix="/api", tags=["chat"])
app.include_router(public_chat.router, prefix="/api/public", tags=["public"])


@app.on_event("startup")
async def startup_event():
    """Initialize application on startup."""
    logger.info("Starting Todo AI Chatbot API")


@app.on_event("shutdown")
async def shutdown_event():
    """Cleanup on shutdown."""
    logger.info("Shutting down Todo AI Chatbot API")


@app.get("/")
async def root():
    """Root endpoint."""
    return {
        "message": "Todo AI Chatbot API",
        "version": "1.0.0",
        "status": "running"
    }


@app.get("/health")
async def health_check():
    """Liveness probe - checks if service is alive."""
    return {
        "status": "healthy",
        "timestamp": "2026-02-08T12:00:00Z"
    }


@app.get("/ready")
async def readiness_check():
    """Readiness probe - checks if service can handle traffic."""
    from src.database.connection import engine
    from datetime import datetime

    try:
        # Test database connectivity
        with engine.connect() as conn:
            conn.execute("SELECT 1")

        return {
            "status": "ready",
            "database": "connected",
            "timestamp": datetime.utcnow().isoformat() + "Z"
        }
    except Exception as e:
        logger.error(f"Readiness check failed: {str(e)}")
        from fastapi import HTTPException
        raise HTTPException(
            status_code=503,
            detail={
                "status": "not_ready",
                "database": "disconnected",
                "error": str(e),
                "timestamp": datetime.utcnow().isoformat() + "Z"
            }
        )
