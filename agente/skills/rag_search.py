import google.generativeai as genai
import psycopg2
from config.settings import GEMINI_API_KEY, DATABASE_URL, EMBEDDING_MODEL, RAG_SIMILARITY_THRESHOLD, RAG_TOP_K, GEMINI_API_HOST

genai.configure(
    api_key=GEMINI_API_KEY,
    client_options={"api_endpoint": GEMINI_API_HOST}
)

def rag_search(message: str) -> list[dict]:
    result = genai.embed_content(
        model=EMBEDDING_MODEL,
        content=message,
        task_type="RETRIEVAL_QUERY"
    )
    query_embedding = result["embedding"]
    
    conn = psycopg2.connect(DATABASE_URL)
    cursor = conn.cursor()
    
    cursor.execute("""
        SELECT id, content, metadata, 1 - (embedding <=> %s::vector) AS similarity
        FROM inventory_embeddings
        WHERE 1 - (embedding <=> %s::vector) > %s
        ORDER BY similarity DESC
        LIMIT %s
    """, (query_embedding, query_embedding, RAG_SIMILARITY_THRESHOLD, RAG_TOP_K))
    
    rows = cursor.fetchall()
    conn.close()
    
    fragments = []
    for r in rows:
        fragments.append({
            "id": r[0],
            "content": r[1],
            "metadata": r[2],
            "similarity": r[3]
        })
    return fragments
