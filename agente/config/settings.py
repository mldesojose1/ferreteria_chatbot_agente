from dotenv import load_dotenv
import os

load_dotenv()

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
GEMINI_API_HOST = "generativelanguage.googleapis.com"
DATABASE_URL = os.getenv("DATABASE_URL")
EMBEDDING_MODEL = "models/gemini-embedding-001"
LLM_MODEL = "gemini-2.5-flash"
RAG_TOP_K = 5
RAG_SIMILARITY_THRESHOLD = 0.75
MAX_HISTORY_LENGTH = 10
