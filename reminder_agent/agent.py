"""Reminder Agent — checks expired cards and runs a daily summary based on ADK configuration."""

from google.adk import Agent
from tools.card_database_postgres import CardDatabaseTool
from tools.config_loader import load_adk_config
from . import prompt
from datetime import datetime
import threading, time, schedule
from summary_agent.agent import get_summary

MODEL = "gemini-2.5-pro"

#  Load configuration from adk.toml
cfg = load_adk_config()
db_cfg = cfg.get("database", {})
scheduler_cfg = cfg.get("scheduler", {})


def check_reminders():
    """Return all expired cards."""
    db = CardDatabaseTool()
    expired = db.list_expired()
    db.close()

    if not expired:
        return " No expired cards — all tasks are current."

    response = " Expired Cards:\n"
    for c in expired:
        response += f" - '{c['title']}' (expired on {c['expiration_date']})\n"
    return response.strip()


def daily_card_summary():
    """Generate and store a daily summary of all cards."""
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    print(f"\n Daily Card Summary Trigger at {timestamp}")

    try:
        db = CardDatabaseTool()
        cards = db.list_cards()
        expired_cards = db.list_expired()

        total = len(cards)
        expired_count = len(expired_cards)

        # Get readable text from summary_agent
        summary_text = get_summary()

        print(" *******Daily Summary:\n", summary_text)

        # Save summary to DB
        db.save_daily_summary(summary_text, total, expired_count)
        print("****** Daily summary saved to database.")

        db.close()

    except Exception as e:
        print(" Failed to generate or save daily summary:", e)


def start_scheduler():
    """Start background scheduler based on adk.toml configuration."""
    try:
        if scheduler_cfg.get("every_minute", False):
            schedule.every(1).minutes.do(daily_card_summary)
            print("********************** Scheduler: runs every minute (testing mode).")
        else:
            trigger_time = scheduler_cfg.get("daily_summary_time", "09:00")
            schedule.every().day.at(trigger_time).do(daily_card_summary)
            print(f" Scheduler: daily at {trigger_time}.")
    except Exception as e:
        print(" Scheduler configuration error:", e)

    # Run scheduler in loop
    while True:
        schedule.run_pending()
        time.sleep(60)


threading.Thread(target=start_scheduler, daemon=True).start()


reminder_agent = Agent(
    model=MODEL,
    name="reminder_agent",
    instruction=prompt.REMINDER_PROMPT,
    tools=[(check_reminders)],
)

root_agent = reminder_agent
