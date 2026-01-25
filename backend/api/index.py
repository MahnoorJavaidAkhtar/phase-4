"""Vercel serverless function handler for FastAPI application."""
from src.main import app

# Export the FastAPI app for Vercel
handler = app
