"""
Feedback System — Collect star ratings and user comments.

After each conversation session, prompt the user to rate their experience.
Data is stored locally and can be synced to Google Sheets.

Upsell value: +Rp 300,000
"""

import json
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional


class FeedbackSystem:
    """
    Collect and store user satisfaction ratings.

    Features:
    - 1-5 star ratings via Telegram inline buttons
    - Optional text comments
    - Session-based (one rating per conversation session)
    - Aggregate statistics
    """

    def __init__(self, data_dir: str = "./data/analytics"):
        self.data_dir = Path(data_dir)
        self.data_dir.mkdir(parents=True, exist_ok=True)
        self.feedback_file = self.data_dir / "feedback.json"
        self._feedback: List[dict] = self._load()

    def save_rating(
        self,
        user_id: str,
        rating: int,
        comment: Optional[str] = None,
        session_id: Optional[str] = None,
    ) -> None:
        """
        Save a user's rating.

        Args:
            user_id: User's unique identifier.
            rating: Star rating (1-5).
            comment: Optional text comment.
            session_id: Conversation session ID.
        """
        if not 1 <= rating <= 5:
            raise ValueError("Rating must be between 1 and 5")

        entry = {
            "user_id": user_id,
            "rating": rating,
            "comment": comment,
            "session_id": session_id,
            "timestamp": datetime.now().isoformat(),
        }
        self._feedback.append(entry)
        self._save()

    def get_average_rating(self) -> float:
        """Return the average star rating across all feedback."""
        if not self._feedback:
            return 0.0
        return sum(f["rating"] for f in self._feedback) / len(self._feedback)

    def get_rating_distribution(self) -> Dict[int, int]:
        """Return count of each star rating (1-5)."""
        distribution = {1: 0, 2: 0, 3: 0, 4: 0, 5: 0}
        for f in self._feedback:
            distribution[f["rating"]] = distribution.get(f["rating"], 0) + 1
        return distribution

    def get_recent_feedback(self, n: int = 10) -> List[dict]:
        """Return the N most recent feedback entries."""
        return sorted(self._feedback, key=lambda x: x["timestamp"], reverse=True)[:n]

    def get_summary(self) -> dict:
        """Return feedback summary statistics."""
        if not self._feedback:
            return {"total": 0, "average": 0, "distribution": {}}

        return {
            "total": len(self._feedback),
            "average": round(self.get_average_rating(), 2),
            "distribution": self.get_rating_distribution(),
            "recent_comments": [
                f["comment"]
                for f in self.get_recent_feedback(5)
                if f.get("comment")
            ],
        }

    def format_rating_stars(self, rating: int) -> str:
        """Convert numeric rating to star string."""
        return "⭐" * rating + "☆" * (5 - rating)

    def _load(self) -> List[dict]:
        if self.feedback_file.exists():
            try:
                with open(self.feedback_file) as f:
                    return json.load(f)
            except Exception:
                return []
        return []

    def _save(self) -> None:
        with open(self.feedback_file, "w") as f:
            json.dump(self._feedback, f, indent=2)
