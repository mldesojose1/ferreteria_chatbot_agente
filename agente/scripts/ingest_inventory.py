import google.generativeai as genai
import psycopg2
import pypdf
import os
from config.settings import GEMINI_API_KEY, DATABASE_URL, EMBEDDING_MODEL, GEMINI_API_HOST

genai.configure(
    api_key=GEMINI_API_KEY,
    client_options={"api_endpoint": GEMINI_API_HOST}
)

def chunk_pdf(filepath: str, chunk_size: int = 512) -> list[str]:
    reader = pypdf.PdfReader(filepath)
    text = ""
    for page in reader.pages:
        text += page.extract_text() + "\n"
    words = text.split()
    chunks = [" ".join(words[i:i + chunk_size]) for i in range(0, len(words), chunk_size)]
    return chunks

def embed_and_store(chunks: list[str], db_conn, source: str):
    cursor = db_conn.cursor()
    for chunk in chunks:
        result = genai.embed_content(
            model=EMBEDDING_MODEL,
            content=chunk,
            task_type="RETRIEVAL_DOCUMENT"
        )
        embedding = result["embedding"]
        cursor.execute(
            """
            INSERT INTO inventory_embeddings (content, embedding, source_file)
            VALUES (%s, %s, %s)
            """,
            (chunk, embedding, source)
        )
    db_conn.commit()

if __name__ == "__main__":
    conn = psycopg2.connect(DATABASE_URL)
    data_dir = "data"
    if os.path.exists(data_dir):
        for filename in os.listdir(data_dir):
            if filename.endswith(".pdf"):
                print(f"Buscando {filename}...")
                filepath = os.path.join(data_dir, filename)
                chunks = chunk_pdf(filepath)
                embed_and_store(chunks, conn, filename)
                print(f"{filename} ingresado con éxito.")
    conn.close()
