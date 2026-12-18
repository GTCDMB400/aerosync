"""
AeroSync AI — Database Schema Migration (Day 5)
Adds conversation_messages, users, and user_sessions tables.
"""

import sqlite3
import os

DB_PATH = (os.getenv("AEROSYNC_DB_PATH") or "").strip() or "./aerosync.db"

def migrate_db():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    # Task 1: Fine-grained Role-Based Conversation History
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS conversation_messages (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        session_id TEXT NOT NULL,
        role TEXT NOT NULL,
        content TEXT NOT NULL,
        timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
    );
    """)

    # Task 4: API Authentication & Multi-User Foundation
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS users (
        id TEXT PRIMARY KEY,
        email TEXT UNIQUE NOT NULL,
        created_at DATETIME DEFAULT CURRENT_TIMESTAMP
    );
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS user_sessions (
        id TEXT PRIMARY KEY,
        user_id TEXT NOT NULL,
        created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (user_id) REFERENCES users(id)
    );
    """)

    conn.commit()
    conn.close()
    print("Database migration complete: Added conversation_messages, users, user_sessions tables.")

if __name__ == "__main__":
    migrate_db()
