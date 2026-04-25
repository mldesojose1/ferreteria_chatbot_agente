import psycopg2
import sys
import os
from dotenv import load_dotenv

load_dotenv()

database_url = os.getenv("DATABASE_URL")

if not database_url:
    print("Error: DATABASE_URL not found in environment")
    sys.exit(1)

try:
    conn = psycopg2.connect(database_url)
    cursor = conn.cursor()
    cursor.execute("SELECT version();")
    db_version = cursor.fetchone()
    print(f"Successfully connected to the database!")
    print(f"Database version: {db_version[0]}")
    
    # Check if inventory_embeddings table exists
    cursor.execute("""
        SELECT EXISTS (
            SELECT FROM information_schema.tables 
            WHERE  table_schema = 'public'
            AND    table_name   = 'inventory_embeddings'
        );
    """)
    table_exists = cursor.fetchone()[0]
    print(f"Table 'inventory_embeddings' exists: {table_exists}")
    
    cursor.close()
    conn.close()
except Exception as e:
    print(f"Database connection error: {e}")
    sys.exit(1)
