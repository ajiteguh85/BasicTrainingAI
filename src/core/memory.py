"""
Memory Management — Keep conversation context across turns.

Types of memory implemented:
  1. ConversationBufferMemory   : Simple buffer (last N messages)
  2. ConversationSummaryMemory  : LLM-summarized history (saves tokens)
  3. InMemoryStore              : Session-based per-user memory dict
"""

import os
from typing import Dict, Optional
from langchain.memory import ConversationBufferWindowMemory, ConversationSummaryMemory
from langchain_core.chat_history import BaseChatMessageHistory
from langchain_community.chat_message_histories import ChatMessageHistory
from .llm import get_fast_llm


# ── Per-user session memory store ─────────────────────────────────────────
_session_store: Dict[str, ChatMessageHistory] = {}


def get_session_history(session_id: str) -> BaseChatMessageHistory:
    """
    Get or create chat history for a specific user session.

    Args:
        session_id: Unique identifier (Telegram user_id, phone number, etc.)

    Returns:
        ChatMessageHistory: The user's conversation history.
    """
    if session_id not in _session_store:
        _session_store[session_id] = ChatMessageHistory()
    return _session_store[session_id]


def clear_session(session_id: str) -> None:
    """Clear memory for a specific user session."""
    if session_id in _session_store:
        _session_store[session_id].clear()


def get_all_sessions() -> Dict[str, int]:
    """Return all active sessions with message counts."""
    return {
        sid: len(history.messages)
        for sid, history in _session_store.items()
    }


def get_memory(memory_type: str = "buffer", k: int = 10) -> ConversationBufferWindowMemory:
    """
    Get a configured memory object for LangChain chains.

    Args:
        memory_type: "buffer" (last k turns) or "summary" (LLM-summarized).
        k: Number of conversation turns to keep in buffer memory.

    Returns:
        Memory object compatible with LangChain ConversationChain.

    Example:
        >>> memory = get_memory(k=5)
        >>> memory.save_context({"input": "Hi"}, {"output": "Hello!"})
    """
    if memory_type == "summary":
        return ConversationSummaryMemory(
            llm=get_fast_llm(),
            return_messages=True,
            memory_key="chat_history",
        )
    else:
        return ConversationBufferWindowMemory(
            k=k,
            return_messages=True,
            memory_key="chat_history",
            output_key="output",
        )
