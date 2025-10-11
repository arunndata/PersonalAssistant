"""Card Agent — manages card creation and listing."""

from google.adk.agents import LlmAgent
from . import prompt
from tools.card_database_postgres import CardDatabaseTool
from datetime import datetime
from dateparser import parse
from typing import Optional

MODEL = "gemini-2.5-pro"

def create_card(title: str, assigned_to: str, expiration_text: str):
    """
    Create a new card. 
    Understands natural time expressions like 'tomorrow', 'next Friday', or 'in 2 hours'.
    """
    now = datetime.now()
    expiration_date = parse(expiration_text, settings={"RELATIVE_BASE": now})

    if not expiration_date:
        return f" I couldn’t interpret '{expiration_text}'. Try 'tomorrow', 'next Monday', or a full date."

    db = CardDatabaseTool()
    db.add_card(title, assigned_to, expiration_date.isoformat())
    return f" Card '{title}' created for {assigned_to}, expiring on {expiration_date.strftime('%Y-%m-%d %H:%M:%S')}."


def list_cards():
    db = CardDatabaseTool()
    return db.list_cards()

def list_expired_cards():
    db = CardDatabaseTool()
    return db.list_expired()

def delete_card(card_id: Optional[int] = None, title: Optional[str] = None, assigned_to: Optional[str] = None):
    """Delete a card by ID, title, or assignee."""
    db = CardDatabaseTool()

    if card_id:
        return db.delete_card(card_id)

    if title:
        card = db.find_card_by_title(title)
        if card:
            return db.delete_card(card["id"])
        return f"⚠️ No card found matching title '{title}'."

    if assigned_to:
        card = db.find_latest_card_by_assignee(assigned_to)
        if card:
            return db.delete_card(card["id"])
        return f"⚠️ No recent card found for {assigned_to}."

    return "⚠️ Please specify which card to remove (by ID, title, or assignee)."


def update_card(
    card_id: Optional[int] = None,
    title: Optional[str] = None,
    assigned_to: Optional[str] = None,
    expiration_text: Optional[str] = None,
    lookup_title: Optional[str] = None
) -> str:
    """Update a card by ID or title (supports natural lookup)."""
    db = CardDatabaseTool()
    if not card_id:
        if lookup_title:
            card = db.find_card_by_title(lookup_title)
            if not card:
                return f"⚠️ No card found matching '{lookup_title}'."
            card_id = card["id"]
        elif assigned_to:
            card = db.find_latest_card_by_assignee(assigned_to)
            if not card:
                return f"⚠️ No latest card found for {assigned_to}."
            card_id = card["id"]
        else:
            return "⚠️ Please specify which card to update."
    return db.update_card(card_id, title, assigned_to, expiration_text)

card_agent = LlmAgent(
    name="card_agent",
    model=MODEL,
    description="Handles creating, listing, and managing cards.",
    instruction=prompt.CARD_AGENT_PROMPT,
    tools=[
        (create_card),
        (list_cards),
        (list_expired_cards),
        (delete_card),
        (update_card),
    ],
)

root_agent = card_agent
