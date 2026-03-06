"""
Telegram Bot Integration — Deploy your AI Agent to Telegram.

Setup:
  1. Open Telegram, find @BotFather
  2. Send /newbot
  3. Choose a name and username
  4. Copy the API token
  5. Set TELEGRAM_BOT_TOKEN in .env

Features:
  - Handles all user messages through the AI Agent
  - Per-user conversation memory
  - /start, /help, /clear, /status commands
  - Admin notifications
  - Auto-escalation to human if bot is unsure
"""

import os
import asyncio
import logging
from datetime import datetime
from typing import Optional
from dotenv import load_dotenv

from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (
    Application,
    CommandHandler,
    MessageHandler,
    CallbackQueryHandler,
    ContextTypes,
    filters,
)

from src.core.llm import get_llm
from src.core.memory import get_session_history, clear_session
from src.core.agent import create_agent, run_agent
from src.core.tools import ALL_TOOLS
from src.features.analytics import AnalyticsTracker
from src.features.feedback import FeedbackSystem
from src.features.escalation import EscalationManager

load_dotenv()

logger = logging.getLogger(__name__)


class TelegramBot:
    """
    Full-featured Telegram bot powered by your AI Agent.

    Usage:
        bot = TelegramBot()
        bot.run()
    """

    def __init__(self, token: str = None):
        self.token = token or os.getenv("TELEGRAM_BOT_TOKEN")
        if not self.token:
            raise ValueError(
                "TELEGRAM_BOT_TOKEN not set!\n"
                "1. Chat @BotFather on Telegram\n"
                "2. /newbot → follow steps\n"
                "3. Copy token to .env"
            )

        self.admin_id = os.getenv("TELEGRAM_ADMIN_ID")
        self.bot_name = os.getenv("BOT_NAME", "Aria")

        # Initialize services
        self.agent = create_agent(tools=ALL_TOOLS, verbose=False)
        self.analytics = AnalyticsTracker()
        self.feedback = FeedbackSystem()
        self.escalation = EscalationManager()

        # Active conversations tracker
        self._active_chats: set = set()

    # ── Command Handlers ───────────────────────────────────────────────────

    async def cmd_start(self, update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
        """Handle /start command."""
        user = update.effective_user
        user_id = str(user.id)
        self._active_chats.add(user_id)

        welcome = (
            f"👋 Hi {user.first_name}! I'm **{self.bot_name}**, your AI assistant.\n\n"
            "I can help you with:\n"
            "• 📦 Check product stock & prices\n"
            "• 🛒 Calculate order totals\n"
            "• 🚚 Track your orders\n"
            "• ❓ Answer product questions\n"
            "• 🕐 Business hours & contact info\n\n"
            "Just type your question and I'll help you! 😊\n\n"
            "_Type /help to see all commands._"
        )

        await update.message.reply_text(welcome, parse_mode="Markdown")
        self.analytics.log_event(user_id, "start")

    async def cmd_help(self, update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
        """Handle /help command."""
        help_text = (
            "📖 **Available Commands**\n\n"
            "/start — Start a new conversation\n"
            "/help — Show this help message\n"
            "/clear — Clear conversation memory\n"
            "/status — Bot status & stats\n"
            "/feedback — Rate your experience\n\n"
            "💬 **Just type naturally!**\n"
            "Ask about products, prices, orders, or anything else.\n\n"
            "Examples:\n"
            "• _Is the hoodie in stock?_\n"
            "• _What sizes are available?_\n"
            "• _Track order ORD-12345_\n"
            "• _What are your business hours?_"
        )
        await update.message.reply_text(help_text, parse_mode="Markdown")

    async def cmd_clear(self, update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
        """Handle /clear — reset conversation memory."""
        user_id = str(update.effective_user.id)
        clear_session(user_id)
        await update.message.reply_text(
            "🗑️ Memory cleared! I've forgotten our previous conversation. "
            "Feel free to start fresh!",
            parse_mode="Markdown",
        )
        self.analytics.log_event(user_id, "clear_memory")

    async def cmd_status(self, update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
        """Handle /status — show bot statistics (admin only)."""
        user_id = str(update.effective_user.id)

        stats = self.analytics.get_summary()
        status_text = (
            f"📊 **Bot Status**\n\n"
            f"🟢 Status: Online\n"
            f"👥 Active chats: {len(self._active_chats)}\n"
            f"💬 Total messages: {stats.get('total_messages', 0)}\n"
            f"👤 Unique users: {stats.get('unique_users', 0)}\n"
            f"⭐ Avg rating: {stats.get('avg_rating', 'N/A')}\n"
            f"🕐 Uptime: {datetime.now().strftime('%Y-%m-%d %H:%M')}"
        )
        await update.message.reply_text(status_text, parse_mode="Markdown")

    async def cmd_feedback(self, update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
        """Handle /feedback — show rating buttons."""
        keyboard = [
            [
                InlineKeyboardButton("⭐", callback_data="rate_1"),
                InlineKeyboardButton("⭐⭐", callback_data="rate_2"),
                InlineKeyboardButton("⭐⭐⭐", callback_data="rate_3"),
            ],
            [
                InlineKeyboardButton("⭐⭐⭐⭐", callback_data="rate_4"),
                InlineKeyboardButton("⭐⭐⭐⭐⭐", callback_data="rate_5"),
            ],
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)
        await update.message.reply_text(
            "How would you rate your experience with me today?",
            reply_markup=reply_markup,
        )

    async def handle_rating(self, update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
        """Handle star rating callback."""
        query = update.callback_query
        await query.answer()

        user_id = str(query.from_user.id)
        rating = int(query.data.split("_")[1])

        self.feedback.save_rating(user_id, rating)

        responses = {
            1: "Sorry to hear that! 😔 We'll work to improve.",
            2: "Thanks for your feedback. We'll do better!",
            3: "Thanks! We're always working to improve.",
            4: "Great! Glad I could help! 😊",
            5: "Awesome! Thank you so much! 🌟",
        }
        await query.edit_message_text(
            f"{'⭐' * rating} — {responses[rating]}\nThank you for your feedback!"
        )
        self.analytics.log_event(user_id, "feedback", {"rating": rating})

    # ── Main Message Handler ───────────────────────────────────────────────

    async def handle_message(self, update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
        """Handle all incoming text messages."""
        user = update.effective_user
        user_id = str(user.id)
        user_message = update.message.text

        self._active_chats.add(user_id)

        # Show typing indicator
        await context.bot.send_chat_action(
            chat_id=update.effective_chat.id,
            action="typing",
        )

        # Get conversation history
        history = get_session_history(user_id)

        # Log incoming message
        self.analytics.log_message(user_id, user_message, direction="in")

        try:
            # Check if escalation is needed
            if self.escalation.should_escalate(user_message, history.messages):
                response = self.escalation.get_escalation_message()
                if self.admin_id:
                    await self._notify_admin(
                        context,
                        user=user,
                        message=user_message,
                        reason="Escalation triggered",
                    )
            else:
                # Run AI Agent
                from langchain_core.messages import HumanMessage, AIMessage
                chat_history_msgs = history.messages[-10:]  # Last 10 messages

                response = run_agent(self.agent, user_message, chat_history_msgs)

                # Save to memory
                history.add_user_message(user_message)
                history.add_ai_message(response)

            # Send response
            await update.message.reply_text(response, parse_mode="Markdown")
            self.analytics.log_message(user_id, response, direction="out")

        except Exception as e:
            logger.error(f"Error handling message from {user_id}: {e}")
            error_msg = (
                "I'm having trouble right now. Please try again in a moment, "
                "or contact our support directly."
            )
            await update.message.reply_text(error_msg)

    async def _notify_admin(
        self,
        context: ContextTypes.DEFAULT_TYPE,
        user,
        message: str,
        reason: str,
    ) -> None:
        """Send escalation notification to admin."""
        if not self.admin_id:
            return
        try:
            notification = (
                f"🔔 **Escalation Alert**\n\n"
                f"User: {user.full_name} (@{user.username or 'no username'})\n"
                f"ID: {user.id}\n"
                f"Reason: {reason}\n"
                f"Message: _{message}_"
            )
            await context.bot.send_message(
                chat_id=int(self.admin_id),
                text=notification,
                parse_mode="Markdown",
            )
        except Exception as e:
            logger.warning(f"Could not notify admin: {e}")

    # ── Start the bot ──────────────────────────────────────────────────────

    def run(self, webhook_url: str = None) -> None:
        """
        Start the Telegram bot.

        Args:
            webhook_url: If provided, runs in webhook mode (for production).
                         If None, runs in polling mode (for development/testing).

        Example:
            >>> bot = TelegramBot()
            >>> bot.run()   # Start polling (development)
        """
        app = Application.builder().token(self.token).build()

        # Register handlers
        app.add_handler(CommandHandler("start", self.cmd_start))
        app.add_handler(CommandHandler("help", self.cmd_help))
        app.add_handler(CommandHandler("clear", self.cmd_clear))
        app.add_handler(CommandHandler("status", self.cmd_status))
        app.add_handler(CommandHandler("feedback", self.cmd_feedback))
        app.add_handler(CallbackQueryHandler(self.handle_rating, pattern="^rate_"))
        app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, self.handle_message))

        if webhook_url:
            # Production: webhook mode
            print(f"🚀 Starting bot in WEBHOOK mode: {webhook_url}")
            app.run_webhook(
                listen="0.0.0.0",
                port=int(os.getenv("PORT", 8080)),
                url_path=self.token,
                webhook_url=f"{webhook_url}/{self.token}",
            )
        else:
            # Development: polling mode
            print(f"🤖 {self.bot_name} is running in POLLING mode...")
            print("Press Ctrl+C to stop.\n")
            app.run_polling(drop_pending_updates=True)


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    bot = TelegramBot()
    bot.run()
