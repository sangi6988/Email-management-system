import sqlite3
from pathlib import Path
from datetime import datetime
from typing import List, Dict, Any

BASE_DIR = Path(__file__).resolve().parents[1]
DB_PATH = BASE_DIR / 'database.db'


def init_db():
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.execute('''
        CREATE TABLE IF NOT EXISTS feedback (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            subject TEXT,
            body TEXT,
            category TEXT,
            priority TEXT,
            confidence REAL,
            reply TEXT,
            thumbs TEXT,
            created_at TEXT
        )
    ''')
    cur.execute('''CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        email TEXT UNIQUE NOT NULL,
        password_hash TEXT NOT NULL,
        created_at TEXT NOT NULL
    )''')
    cur.execute('''CREATE TABLE IF NOT EXISTS emails (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER NOT NULL,
        sender TEXT,
        receiver TEXT,
        subject TEXT,
        body TEXT NOT NULL,
        received_at TEXT NOT NULL
    )''')
    conn.commit()
    conn.close()


def create_user(name: str, email: str, password_hash: str):
    init_db()
    conn = sqlite3.connect(DB_PATH)
    try:
        cur = conn.execute('INSERT INTO users (name, email, password_hash, created_at) VALUES (?, ?, ?, ?)',
                           (name, email.lower(), password_hash, datetime.utcnow().isoformat()))
        conn.commit()
        return {"id": cur.lastrowid, "name": name, "email": email.lower()}
    except sqlite3.IntegrityError:
        return None
    finally:
        conn.close()


def get_user_by_email(email: str):
    init_db()
    conn = sqlite3.connect(DB_PATH)
    row = conn.execute('SELECT id, name, email, password_hash FROM users WHERE email = ?', (email.lower(),)).fetchone()
    conn.close()
    if not row:
        return None
    return dict(zip(('id', 'name', 'email', 'password_hash'), row))


def insert_email(user_id: int, sender: str, receiver: str, subject: str, body: str):
    init_db()
    conn = sqlite3.connect(DB_PATH)
    cur = conn.execute('INSERT INTO emails (user_id, sender, receiver, subject, body, received_at) VALUES (?, ?, ?, ?, ?, ?)',
                       (user_id, sender, receiver, subject, body, datetime.utcnow().isoformat()))
    conn.commit()
    email_id = cur.lastrowid
    conn.close()
    return email_id


def list_emails(user_id: int, limit: int = 100):
    init_db()
    conn = sqlite3.connect(DB_PATH)
    rows = conn.execute('SELECT id, sender, receiver, subject, body, received_at FROM emails WHERE user_id = ? ORDER BY id DESC LIMIT ?', (user_id, limit)).fetchall()
    conn.close()
    keys = ('id', 'sender', 'receiver', 'subject', 'body', 'received_at')
    return [dict(zip(keys, row)) for row in rows]


def insert_feedback(subject: str, body: str, category: str, priority: str, confidence: float, reply: str, thumbs: str):
    init_db()
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.execute('''INSERT INTO feedback (subject, body, category, priority, confidence, reply, thumbs, created_at)
                   VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                ''', (subject, body, category, priority, confidence, reply, thumbs, datetime.utcnow().isoformat()))
    conn.commit()
    rowid = cur.lastrowid
    conn.close()
    return rowid


def list_feedbacks(limit: int = 100) -> List[Dict[str, Any]]:
    init_db()
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.execute('SELECT id, subject, body, category, priority, confidence, reply, thumbs, created_at FROM feedback ORDER BY id DESC LIMIT ?', (limit,))
    rows = cur.fetchall()
    conn.close()
    keys = ['id','subject','body','category','priority','confidence','reply','thumbs','created_at']
    return [dict(zip(keys, r)) for r in rows]


init_db()
