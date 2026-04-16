from dotenv import load_dotenv
import os

load_dotenv()

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
DATABASE_URL = os.getenv("DATABASE_URL")
EMBEDDING_MODEL = "models/text-embedding-004"
LLM_MODEL = "gemini-1.5-flash"
RAG_TOP_K = 5
RAG_SIMILARITY_THRESHOLD = 0.75
MAX_HISTORY_LENGTH = 10
