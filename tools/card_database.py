import os
import sqlite3
from datetime import datetime
from typing import List, Dict

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, "..", "data", "cards.db")

class CardDatabaseTool:
    def __init__(self):
        os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
        self.conn = sqlite3.connect(DB_PATH, check_same_thread=False)
        self.create_table()

    def create_table(self):
        self.conn.execute("""
        CREATE TABLE IF NOT EXISTS cards (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT,
            assigned_to TEXT,
            status TEXT,
            created_date TEXT,
            expiration_date TEXT
        )
        """)
        self.conn.commit()

    def add_card(self, title, assigned_to, expiration_date):
        created_date = datetime.now().isoformat()
        self.conn.execute("""
            INSERT INTO cards (title, assigned_to, status, created_date, expiration_date)
            VALUES (?, ?, 'active', ?, ?)
        """, (title, assigned_to, created_date, expiration_date))
        self.conn.commit()

    def list_cards(self) -> List[Dict]:
        cursor = self.conn.execute("SELECT * FROM cards")
        cols = [d[0] for d in cursor.description]
        return [dict(zip(cols, row)) for row in cursor.fetchall()]

    def list_expired(self) -> List[Dict]:
        now = datetime.now().isoformat()
        cursor = self.conn.execute("SELECT * FROM cards WHERE expiration_date < ?", (now,))
        cols = [d[0] for d in cursor.description]
        return [dict(zip(cols, row)) for row in cursor.fetchall()]
