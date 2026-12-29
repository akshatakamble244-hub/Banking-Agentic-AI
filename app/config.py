
"""All settings in one place. Values come from the .env file."""

import os
from pathlib import Path
from dotenv import load_dotenv

# Load .env from project root
BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / ".env")

# Project directories
DATA_DIR = BASE_DIR / "data"
POLICY_DIR = DATA_DIR / "policies"
SCHEMA_FILE = DATA_DIR / "schema.sql"
CHROMA_DIR = BASE_DIR / "chroma_db"

# MySQL Database
DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "mysql+pymysql://localhost:3306/banking_db"
)

# Gemini API Configuration
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")

LLM_MODEL = os.getenv(
    "LLM_MODEL",
    "gemini-2.5-flash"
)

# Embedding Configuration
EMBEDDING_MODEL = os.getenv(
    "EMBEDDING_MODEL",
    "models/gemini-embedding-001"
)

# FastAPI URL
API_URL = os.getenv(
    "API_URL",
    "http://localhost:8000"
)
