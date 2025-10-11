import psycopg2
from datetime import datetime
from typing import List, Dict
from dateparser import parse
from tools.config_loader import load_adk_config


class CardDatabaseTool:
    def __init__(self):
        # Connect to your PostgreSQL database
        cfg = load_adk_config()["database"]
        self.conn = psycopg2.connect(
            database=cfg["name"],
            user=cfg["user"],
            password=cfg["password"],
            host=cfg["host"],
            port=cfg["port"]
        )
        self.cursor = self.conn.cursor()
        self.create_table()
        self.create_summary_table()

    def create_table(self):
        """Create cards table if it doesn't exist"""
        self.cursor.execute("""
            CREATE TABLE IF NOT EXISTS cards (
                id SERIAL PRIMARY KEY,
                title TEXT,
                assigned_to TEXT,
                status TEXT,
                created_date TIMESTAMP,
                expiration_date TIMESTAMP
            )
        """)
        self.conn.commit()


    
    def create_summary_table(self):
        """Create cards table if it doesn't exist"""

        self.cursor.execute("""
            CREATE TABLE IF NOT EXISTS daily_summary (
                id SERIAL PRIMARY KEY,
                summary_text TEXT,
                total_cards INTEGER,
                expired_cards INTEGER,
                created_at TIMESTAMP DEFAULT NOW()
            )
        """)
        self.conn.commit()

    def add_card(self, title, assigned_to, expiration_date):
        created_date = datetime.now()
        self.cursor.execute("""
            INSERT INTO cards (title, assigned_to, status, created_date, expiration_date)
            VALUES (%s, %s, %s, %s, %s)
        """, (title, assigned_to, 'active', created_date, expiration_date))
        self.conn.commit()
        return f" Card '{title}' created for {assigned_to}."

    def list_cards(self) -> List[Dict]:
        """List all cards"""
        self.cursor.execute("SELECT * FROM cards ORDER BY id DESC;")
        rows = self.cursor.fetchall()
        cols = [desc[0] for desc in self.cursor.description]
        return [dict(zip(cols, row)) for row in rows]

    def list_expired(self) -> List[Dict]:
        """List expired cards"""
        self.cursor.execute("SELECT * FROM cards WHERE expiration_date < NOW();")
        rows = self.cursor.fetchall()
        cols = [desc[0] for desc in self.cursor.description]
        return [dict(zip(cols, row)) for row in rows]

    def update_status(self, card_id: int, new_status: str):
        """Update card status"""
        self.cursor.execute(
            "UPDATE cards SET status = %s WHERE id = %s;",
            (new_status, card_id)
        )
        self.conn.commit()
        return f" Card {card_id} status updated to '{new_status}'."

    def take_back_card(self, card_id: int):
        """Mark a card as 'taken_back'"""
        self.cursor.execute(
            "UPDATE cards SET status = 'taken_back' WHERE id = %s;",
            (card_id,)
        )
        self.conn.commit()
        return f" Card {card_id} has been taken back."
    
    def save_daily_summary(self, summary_text: str, total: int, expired: int):
        self.cursor.execute("""
            INSERT INTO daily_summary (summary_text, total_cards, expired_cards)
            VALUES (%s, %s, %s)
        """, (summary_text, total, expired))
        self.conn.commit()

    def find_card_by_title(self, title_text: str):
        """Find the most relevant card by title fragment (case-insensitive)."""
        self.cursor.execute("""
            SELECT * FROM cards
            WHERE LOWER(title) LIKE LOWER(%s)
            ORDER BY created_date DESC
            LIMIT 1;
        """, (f"%{title_text}%",))
        row = self.cursor.fetchone()
        if not row:
            return None
        cols = [desc[0] for desc in self.cursor.description]
        return dict(zip(cols, row))

    def find_latest_card_by_assignee(self, assignee: str):
        """Find the latest card assigned to a given person."""
        self.cursor.execute("""
            SELECT * FROM cards
            WHERE LOWER(assigned_to) = LOWER(%s)
            ORDER BY created_date DESC
            LIMIT 1;
        """, (assignee,))
        row = self.cursor.fetchone()
        if not row:
            return None
        cols = [desc[0] for desc in self.cursor.description]
        return dict(zip(cols, row))

    #  NEW: view all saved summaries
    def list_summaries(self) -> List[Dict]:
        self.cursor.execute("SELECT * FROM daily_summary ORDER BY created_at DESC;")
        rows = self.cursor.fetchall()
        cols = [desc[0] for desc in self.cursor.description]
        return [dict(zip(cols, row)) for row in rows]
    
    #  Delete a card by ID
    def delete_card(self, card_id: int):
        self.cursor.execute("DELETE FROM cards WHERE id = %s RETURNING id;", (card_id,))
        deleted = self.cursor.fetchone()
        self.conn.commit()
        if deleted:
            return f" Card {card_id} deleted successfully."
        else:
            return f" Card with ID {card_id} not found."

    #  Update card details (title, assigned_to, expiration_date)
    def update_card(self, card_id, title=None, assigned_to=None, expiration_text=None):
        """Update one or more fields of a card safely."""
        fields = []
        values = []

        if title:
            fields.append("title = %s")
            values.append(title)

        if assigned_to:
            fields.append("assigned_to = %s")
            values.append(assigned_to)

        if expiration_text:
            expiration_date = parse(expiration_text, settings={"RELATIVE_BASE": datetime.now()})
            if expiration_date:
                fields.append("expiration_date = %s")
                values.append(expiration_date.isoformat())
            else:
                return f" Could not interpret expiration date: '{expiration_text}'."

        if not fields:
            return " No updates provided."

        #  Proper UPDATE query
        query = f"""
            UPDATE cards
            SET {', '.join(fields)}
            WHERE id = %s
            RETURNING id, title, assigned_to, expiration_date;
        """
        values.append(card_id)

        self.cursor.execute(query, tuple(values))
        updated = self.cursor.fetchone()
        self.conn.commit()

        if updated:
            return f" Card {updated[0]} updated successfully: title='{updated[1]}', assigned_to='{updated[2]}', expires={updated[3]}"
        else:
            return f" Card with ID {card_id} not found."

    def close(self):
        """Close DB connection"""
        self.cursor.close()
        self.conn.close()
