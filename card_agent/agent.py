"""Card Agent — manages card creation and listing."""

from google.adk.agents import LlmAgent

from . import prompt
from tools.card_database import CardDatabaseTool

MODEL = "gemini-2.5-pro"

def create_card(title: str, assigned_to: str, expiration_date: str):
    db = CardDatabaseTool()
    db.add_card(title, assigned_to, expiration_date)
    return f" Card '{title}' created for {assigned_to}."

def list_cards():
    db = CardDatabaseTool()
    return db.list_cards()

def list_expired_cards():
    db = CardDatabaseTool()
    return db.list_expired()

card_agent = LlmAgent(
    name="card_agent",
    model=MODEL,
    description="Handles creating, listing, and managing cards.",
    instruction=prompt.CARD_AGENT_PROMPT,
    tools=[
        (create_card),
        (list_cards),
        (list_expired_cards),
    ],
)

root_agent = card_agent
