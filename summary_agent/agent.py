"""Summary Agent — provides stats on cards."""

from google.adk import Agent
from tools.card_database_postgres import CardDatabaseTool
from . import prompt

MODEL = "gemini-2.5-pro"




def get_summary():
    db = CardDatabaseTool()
    cards = db.list_cards()
    total = len(cards)
    expired = len(db.list_expired())
    return f" You have {total} cards total, with {expired} expired."

summary_agent = Agent(
    model=MODEL,
    name="summary_agent",
    instruction=prompt.SUMMARY_PROMPT,
    tools=[get_summary],
)

root_agent = summary_agent