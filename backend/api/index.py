"""Vercel serverless function handler for FastAPI application."""
import sys
import os

# Add the parent directory to the path so we can import from src
backend_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, backend_dir)

# Import after path is set
from src.main import app
from mangum import Mangum

# Create Mangum handler for AWS Lambda/Vercel compatibility
handler = Mangum(app, lifespan="off")

# Export for Vercel
app = handler
