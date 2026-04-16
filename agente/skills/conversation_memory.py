import psycopg2
from config.settings import DATABASE_URL, MAX_HISTORY_LENGTH

def get_history(session_id: str) -> list[dict]:
    conn = psycopg2.connect(DATABASE_URL)
    cursor = conn.cursor()
    cursor.execute("""
        SELECT role, content
        FROM chat_messages
        WHERE session_id = %s
        ORDER BY created_at DESC
        LIMIT %s
    """, (session_id, MAX_HISTORY_LENGTH))
    rows = cursor.fetchall()
    conn.close()
    
    history = []
    for r in reversed(rows):
        role = "user" if r[0] == "user" else "model"
        history.append({"role": role, "parts": [{"text": r[1]}]})
    return history

def save_message(session_id: str, role: str, content: str):
    conn = psycopg2.connect(DATABASE_URL)
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO chat_messages (session_id, role, content, created_at)
        VALUES (%s, %s, %s, NOW())
    """, (session_id, role, content))
    conn.commit()
    conn.close()
