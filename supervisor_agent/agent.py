"""Supervisor Agent — orchestrates sub-agents."""

from google.adk.agents import LlmAgent
from google.adk.tools.agent_tool import AgentTool
from . import prompt
from card_agent.agent import root_agent as card_agent
from reminder_agent.agent import root_agent as reminder_agent
from summary_agent.agent import root_agent as summary_agent

MODEL = "gemini-2.5-pro"

supervisor_agent = LlmAgent(
    name="supervisor_agent",
    model=MODEL,
    description="Coordinates card, reminder, and summary agents.",
    instruction=prompt.SUPERVISOR_PROMPT,
    tools=[
        AgentTool(agent=card_agent),
        AgentTool(agent=reminder_agent),
        AgentTool(agent=summary_agent),
    ],
)

root_agent = supervisor_agent
