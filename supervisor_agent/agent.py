"""Supervisor Agent — orchestrates sub-agents."""
from datetime import datetime
from google.adk.agents import LlmAgent
from google.adk.tools.agent_tool import AgentTool
from . import prompt
from card_agent.agent import root_agent as card_agent
from reminder_agent.agent import root_agent as reminder_agent
from summary_agent.agent import root_agent as summary_agent

from datetime import datetime
import threading, time, schedule
from summary_agent.agent import get_summary
from tools.card_database_postgres import CardDatabaseTool
from reminder_agent.agent import daily_card_summary, start_scheduler

MODEL = "gemini-2.5-pro"
current_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")


supervisor_agent = LlmAgent(
    name="supervisor_agent",
    model=MODEL,
    description="Coordinates card, reminder, and summary agents.",
    instruction=f"""
You are a time-aware supervisor agent. 
The current system date and time is: {current_time}.
Use this to interpret relative expressions like 'today', 'tomorrow', or 'next Monday'.
{prompt.SUPERVISOR_PROMPT}
""",
    tools=[
        AgentTool(agent=card_agent),
        AgentTool(agent=reminder_agent),
        AgentTool(agent=summary_agent),
    ],
)

root_agent = supervisor_agent



#  Launch scheduler in background thread
threading.Thread(target=start_scheduler, daemon=True).start()
