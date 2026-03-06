"""
BasicTrainingAI — Main Entry Point
====================================
Run your AI Agent chatbot from the command line.

Usage:
    python main.py telegram       # Run Telegram bot
    python main.py cli            # Run in terminal (for testing)
    python main.py demo           # Quick demo with sample questions
    python main.py analytics      # Show analytics dashboard
"""

import sys
import os
from dotenv import load_dotenv

load_dotenv()


def run_telegram():
    """Launch the Telegram bot."""
    from src.channels.telegram_bot import TelegramBot
    print("🚀 Starting Telegram Bot...")
    bot = TelegramBot()
    bot.run()


def run_cli():
    """Run the agent in CLI mode for testing."""
    from src.core.agent import create_agent, run_agent
    from src.core.memory import get_session_history

    bot_name = os.getenv("BOT_NAME", "Aria")
    print(f"\n{'=' * 55}")
    print(f"  🤖 {bot_name} — AI Agent CLI")
    print(f"  Powered by Llama 3.3 70B (Groq) — FREE")
    print(f"{'=' * 55}")
    print("  Commands: 'quit' to exit, 'clear' to reset memory\n")

    agent = create_agent(verbose=False)
    session_id = "cli_session"
    history = get_session_history(session_id)

    while True:
        try:
            user_input = input("You: ").strip()
        except (KeyboardInterrupt, EOFError):
            print(f"\n{bot_name}: Goodbye! 👋")
            break

        if not user_input:
            continue
        if user_input.lower() in ("quit", "exit"):
            print(f"{bot_name}: Goodbye! 👋")
            break
        if user_input.lower() == "clear":
            history.clear()
            print(f"{bot_name}: Memory cleared!")
            continue

        response = run_agent(agent, user_input, history.messages)
        history.add_user_message(user_input)
        history.add_ai_message(response)
        print(f"{bot_name}: {response}\n")


def run_demo():
    """Run a quick demo with predefined test questions."""
    from src.core.agent import create_agent, run_agent

    bot_name = os.getenv("BOT_NAME", "Aria")
    agent = create_agent(verbose=True)

    demo_questions = [
        "Is the hoodie in stock?",
        "How much for 2 hoodies?",
        "What are your business hours?",
        "What is your return policy?",
    ]

    print(f"\n🎯 Demo: {bot_name} AI Agent\n{'=' * 50}\n")
    for q in demo_questions:
        print(f"👤 User: {q}")
        response = run_agent(agent, q)
        print(f"🤖 {bot_name}: {response}\n")


def show_analytics():
    """Display the analytics dashboard."""
    from src.features.analytics import AnalyticsTracker
    tracker = AnalyticsTracker()
    tracker.print_dashboard()


def main():
    commands = {
        "telegram": run_telegram,
        "cli": run_cli,
        "demo": run_demo,
        "analytics": show_analytics,
    }

    mode = sys.argv[1] if len(sys.argv) > 1 else "cli"

    if mode not in commands:
        print(f"Usage: python main.py [{' | '.join(commands.keys())}]")
        print("\nModes:")
        print("  telegram   — Run Telegram bot (requires TELEGRAM_BOT_TOKEN)")
        print("  cli        — Interactive terminal chat (for testing)")
        print("  demo       — Run sample demo questions")
        print("  analytics  — Show analytics dashboard")
        sys.exit(1)

    commands[mode]()


if __name__ == "__main__":
    main()
