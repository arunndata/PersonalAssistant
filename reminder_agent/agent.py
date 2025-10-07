"""Reminder Agent — checks expired cards."""

from google.adk import Agent
#from google.adk.tools.python_tool import PythonTool
from tools.card_database import CardDatabaseTool
from . import prompt

MODEL = "gemini-2.5-pro"


def check_reminders():
    """Return all expired cards."""
    db = CardDatabaseTool()
    expired = db.list_expired()
    if not expired:
        return " No expired cards — all tasks are current."
    return [f" '{c['title']}' expired on {c['expiration_date']}" for c in expired]

reminder_agent = Agent(
    model=MODEL,
    name="reminder_agent",
    instruction=prompt.REMINDER_PROMPT,
    tools=[(check_reminders)]
)

root_agent = reminder_agent
