# Placeholder for future SQLite persistence
import sqlite3, os, json

def init_db(db_path):
    os.makedirs(os.path.dirname(db_path), exist_ok=True)
    con = sqlite3.connect(db_path)
    cur = con.cursor()
    cur.execute("""
    CREATE TABLE IF NOT EXISTS settings (k TEXT PRIMARY KEY, v TEXT)
    """)
    con.commit()
    con.close()
