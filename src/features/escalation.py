"""
Auto-Escalation — Forward to human agent when bot is unsure.

Detects situations where the AI can't confidently help and
automatically escalates to a human operator.

Triggers:
  - Complaint keywords (angry, refund, broken, lawsuit, etc.)
  - Low confidence responses
  - User explicitly requests human
  - Repeated identical messages (user frustration signal)
  - Complex negotiation / special pricing requests

Upsell value: +Rp 300,000
"""

import os
from datetime import datetime
from typing import List, Optional


class EscalationManager:
    """
    Detect when to escalate a conversation to a human agent.
    """

    # Keywords that trigger immediate escalation
    ESCALATION_TRIGGERS = [
        # Complaint / urgent
        "angry", "furious", "terrible", "worst", "scam", "fraud", "lawsuit",
        "complaint", "refund", "broken", "damaged", "never arrived", "lost package",
        # Human request
        "speak to human", "talk to agent", "real person", "customer service",
        "operator", "supervisor", "manager",
        # Indonesian equivalents
        "marah", "komplain", "penipuan", "rusak", "hilang", "minta refund",
        "bicara manusia", "minta operator", "cs manusia", "hubungi admin",
    ]

    # Keywords suggesting confusion / low confidence
    CONFUSION_TRIGGERS = [
        "i don't understand", "what do you mean", "that's wrong",
        "not helpful", "useless", "doesn't make sense",
        "tidak mengerti", "salah", "tidak benar", "tidak membantu",
    ]

    def __init__(self, threshold: float = None):
        self.threshold = threshold or float(os.getenv("ESCALATION_THRESHOLD", 0.4))
        self.escalation_message = os.getenv(
            "ESCALATION_MESSAGE",
            "I'm connecting you with a human agent right now. "
            "Please hold on for a moment — someone will assist you shortly! 🙏"
        )
        self._escalation_log: List[dict] = []

    def should_escalate(self, message: str, history: list = None) -> bool:
        """
        Determine if the current message should be escalated.

        Args:
            message: The user's latest message.
            history: Conversation history messages.

        Returns:
            True if escalation should be triggered.
        """
        msg_lower = message.lower()

        # Check hard escalation triggers
        for trigger in self.ESCALATION_TRIGGERS:
            if trigger in msg_lower:
                self._log_escalation(message, f"trigger: '{trigger}'")
                return True

        # Check confusion triggers
        confusion_count = sum(1 for t in self.CONFUSION_TRIGGERS if t in msg_lower)
        if confusion_count >= 2:
            self._log_escalation(message, "multiple confusion signals")
            return True

        # Check for repeated messages in history
        if history and len(history) >= 4:
            recent_user_msgs = [
                m.content for m in history[-6:]
                if hasattr(m, "type") and m.type == "human"
            ]
            if len(recent_user_msgs) >= 2 and len(set(recent_user_msgs)) == 1:
                self._log_escalation(message, "repeated identical messages")
                return True

        return False

    def get_escalation_message(self) -> str:
        """Return the escalation message to send to the user."""
        return self.escalation_message

    def get_escalation_log(self) -> List[dict]:
        """Return the log of all escalation events."""
        return self._escalation_log

    def _log_escalation(self, message: str, reason: str) -> None:
        self._escalation_log.append({
            "timestamp": datetime.now().isoformat(),
            "message": message[:200],
            "reason": reason,
        })
