"""
Analytics Dashboard — Track chatbot performance and user insights.

Tracks:
  - Total messages (in/out)
  - Unique users
  - Most popular questions/topics
  - Response times
  - User satisfaction ratings
  - Peak usage hours

Upsell value: +Rp 500,000
"""

import json
import os
from collections import Counter, defaultdict
from datetime import datetime, timedelta
from pathlib import Path
from typing import Dict, List, Optional, Any


class AnalyticsTracker:
    """
    Track and analyze chatbot usage metrics.

    Data is stored locally as JSON (no external service needed).
    For production, connect to a database or monitoring service.
    """

    def __init__(self, data_dir: str = "./data/analytics"):
        self.data_dir = Path(data_dir)
        self.data_dir.mkdir(parents=True, exist_ok=True)
        self.events_file = self.data_dir / "events.json"
        self.messages_file = self.data_dir / "messages.json"
        self._events: List[dict] = self._load_json(self.events_file, [])
        self._messages: List[dict] = self._load_json(self.messages_file, [])

    def log_event(self, user_id: str, event_type: str, data: dict = None) -> None:
        """
        Log a user event (start, clear, feedback, escalation, etc.).

        Args:
            user_id: Unique user identifier.
            event_type: Type of event (start, clear_memory, feedback, etc.)
            data: Optional additional data.
        """
        event = {
            "user_id": user_id,
            "event": event_type,
            "timestamp": datetime.now().isoformat(),
            "data": data or {},
        }
        self._events.append(event)
        self._save_json(self.events_file, self._events[-10000:])  # Keep last 10k events

    def log_message(self, user_id: str, text: str, direction: str = "in") -> None:
        """
        Log an incoming or outgoing message.

        Args:
            user_id: User identifier.
            text: Message content.
            direction: "in" (from user) or "out" (from bot).
        """
        message = {
            "user_id": user_id,
            "direction": direction,
            "text": text[:500],  # Truncate long messages
            "length": len(text),
            "timestamp": datetime.now().isoformat(),
            "hour": datetime.now().hour,
        }
        self._messages.append(message)
        self._save_json(self.messages_file, self._messages[-50000:])

    def get_summary(self) -> Dict[str, Any]:
        """
        Get a summary of bot performance metrics.

        Returns:
            Dict with key metrics.
        """
        if not self._messages:
            return {
                "total_messages": 0,
                "unique_users": 0,
                "avg_rating": "N/A",
                "messages_today": 0,
            }

        user_messages = [m for m in self._messages if m["direction"] == "in"]
        today = datetime.now().date()
        today_messages = [
            m for m in user_messages
            if datetime.fromisoformat(m["timestamp"]).date() == today
        ]

        # Get ratings from feedback events
        ratings = [
            e["data"]["rating"]
            for e in self._events
            if e["event"] == "feedback" and "rating" in e.get("data", {})
        ]

        unique_users = len(set(m["user_id"] for m in user_messages))

        return {
            "total_messages": len(user_messages),
            "unique_users": unique_users,
            "messages_today": len(today_messages),
            "avg_rating": f"{sum(ratings)/len(ratings):.1f}/5" if ratings else "N/A",
            "total_ratings": len(ratings),
            "period": f"All time",
        }

    def get_popular_questions(self, top_n: int = 10) -> List[Dict]:
        """
        Get the most frequently asked questions/topics.

        Args:
            top_n: Number of top questions to return.

        Returns:
            List of (question_snippet, count) tuples.
        """
        user_messages = [m["text"] for m in self._messages if m["direction"] == "in"]

        # Simple word frequency analysis
        word_counter: Counter = Counter()
        topic_keywords = {
            "stock": ["stock", "available", "stok", "tersedia"],
            "price": ["price", "harga", "berapa", "cost"],
            "order": ["order", "tracking", "resi", "pesanan"],
            "shipping": ["shipping", "delivery", "kirim", "ekspedisi"],
            "return": ["return", "refund", "retur", "kembali"],
            "hours": ["hours", "open", "jam", "buka"],
        }

        topic_counts: Counter = Counter()
        for msg in user_messages:
            msg_lower = msg.lower()
            for topic, keywords in topic_keywords.items():
                if any(kw in msg_lower for kw in keywords):
                    topic_counts[topic] += 1

        return [
            {"topic": topic, "count": count}
            for topic, count in topic_counts.most_common(top_n)
        ]

    def get_peak_hours(self) -> Dict[int, int]:
        """Return message count per hour of day (0-23)."""
        hour_counts: Counter = Counter()
        for m in self._messages:
            if m["direction"] == "in":
                hour_counts[m.get("hour", 0)] += 1
        return dict(sorted(hour_counts.items()))

    def get_daily_stats(self, days: int = 7) -> List[Dict]:
        """Get message statistics for the last N days."""
        stats = []
        today = datetime.now().date()

        for i in range(days - 1, -1, -1):
            target_date = today - timedelta(days=i)
            day_messages = [
                m for m in self._messages
                if datetime.fromisoformat(m["timestamp"]).date() == target_date
            ]
            stats.append({
                "date": target_date.isoformat(),
                "total": len(day_messages),
                "incoming": len([m for m in day_messages if m["direction"] == "in"]),
                "unique_users": len(set(m["user_id"] for m in day_messages)),
            })

        return stats

    def print_dashboard(self) -> None:
        """Print a text-based analytics dashboard to the console."""
        summary = self.get_summary()
        popular = self.get_popular_questions(5)
        daily = self.get_daily_stats(7)

        print("\n" + "=" * 50)
        print("  📊 CHATBOT ANALYTICS DASHBOARD")
        print("=" * 50)
        print(f"  Total Messages : {summary['total_messages']}")
        print(f"  Unique Users   : {summary['unique_users']}")
        print(f"  Today's Msgs   : {summary['messages_today']}")
        print(f"  Avg Rating     : {summary['avg_rating']}")
        print("\n  📈 LAST 7 DAYS:")
        for day in daily:
            bar = "█" * min(day["total"], 30)
            print(f"  {day['date']}: {bar} {day['total']} msgs")
        print("\n  🔥 TOP TOPICS:")
        for item in popular:
            print(f"  • {item['topic'].title()}: {item['count']} questions")
        print("=" * 50 + "\n")

    @staticmethod
    def _load_json(path: Path, default):
        if path.exists():
            try:
                with open(path) as f:
                    return json.load(f)
            except Exception:
                return default
        return default

    @staticmethod
    def _save_json(path: Path, data) -> None:
        with open(path, "w") as f:
            json.dump(data, f, indent=2)
