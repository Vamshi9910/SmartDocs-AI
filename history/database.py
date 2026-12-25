
import sqlite3
import json
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = BASE_DIR / "chat_history.db"


def get_connection():
    connection = sqlite3.connect(DB_PATH)
    connection.execute("PRAGMA foreign_keys = ON")
    return connection


def create_tables():
    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS conversations (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            title TEXT NOT NULL,
            selected_document TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS messages (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            conversation_id INTEGER NOT NULL,
            role TEXT NOT NULL,
            content TEXT NOT NULL,
            sources TEXT DEFAULT '[]',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (conversation_id)
                REFERENCES conversations(id)
                ON DELETE CASCADE
        )
    """)

    # Add sources column if an older messages table already exists.
    columns = [
        row[1] for row in cursor.execute(
            "PRAGMA table_info(messages)"
        ).fetchall()
    ]

    if "sources" not in columns:
        cursor.execute("""
            ALTER TABLE messages
            ADD COLUMN sources TEXT DEFAULT '[]'
        """)

    connection.commit()
    connection.close()


def create_conversation(user_id, title, selected_document):
    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        INSERT INTO conversations
        (user_id, title, selected_document)
        VALUES (?, ?, ?)
    """, (user_id, title, selected_document))

    conversation_id = cursor.lastrowid

    connection.commit()
    connection.close()

    return conversation_id


def save_message(conversation_id, role, content, sources=None):
    connection = get_connection()
    cursor = connection.cursor()

    sources_json = json.dumps(sources or [])

    cursor.execute("""
        INSERT INTO messages
        (conversation_id, role, content, sources)
        VALUES (?, ?, ?, ?)
    """, (conversation_id, role, content, sources_json))

    connection.commit()
    connection.close()


def get_conversations(user_id):
    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        SELECT id, title, selected_document, created_at
        FROM conversations
        WHERE user_id = ?
        ORDER BY id DESC
    """, (user_id,))

    conversations = cursor.fetchall()
    connection.close()

    return conversations


def get_messages(conversation_id):
    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        SELECT role, content, sources
        FROM messages
        WHERE conversation_id = ?
        ORDER BY id ASC
    """, (conversation_id,))

    rows = cursor.fetchall()
    connection.close()

    messages = []

    for role, content, sources_json in rows:
        messages.append({
            "role": role,
            "content": content,
            "sources": json.loads(sources_json or "[]")
        })

    return messages


def delete_conversation(conversation_id, user_id):
    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        DELETE FROM conversations
        WHERE id = ? AND user_id = ?
    """, (conversation_id, user_id))

    connection.commit()
    connection.close()
