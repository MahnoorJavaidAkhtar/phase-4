"""Vercel serverless function handler for FastAPI application."""
import sys
import os

# Add the parent directory to the path so we can import from src
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.main import app
from mangum import Mangum

# Create Mangum handler for AWS Lambda/Vercel compatibility
handler = Mangum(app, lifespan="off")
