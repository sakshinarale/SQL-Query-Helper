"""All settings are read from the .env file."""
import os

from dotenv import load_dotenv

load_dotenv()

DB_CONFIG = {
    "host": os.getenv("DB_HOST", "localhost"),
    "port": int(os.getenv("DB_PORT", "3306")),
    "user": os.getenv("DB_USER", "sql_helper"),
    "password": os.getenv("DB_PASSWORD", "Helper@123"),
    "database": os.getenv("DB_NAME", "ecommerce_db"),
}

OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "qwen2.5-coder:3b")
OLLAMA_URL = os.getenv("OLLAMA_URL", "http://localhost:11434")
MAX_ROWS = int(os.getenv("MAX_ROWS", "200"))
