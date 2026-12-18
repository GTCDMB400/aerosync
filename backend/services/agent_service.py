"""
AeroSync AI — Agent Service Integration Layer
"""

import sys
import os

root_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), "../.."))
if root_dir not in sys.path:
    sys.path.insert(0, root_dir)

from agent import run_agent_query, _save_message

def execute_user_query(question: str, session_id: str = "default_session") -> str:
    """Dispatches user prompt to Vultr inference agent with session tracking."""
    return run_agent_query(question, session_id=session_id)

def save_conversation(user_id: str, session_id: str, question: str, answer: str):
    """Legacy helper for session persistence."""
    _save_message(session_id, "user", question)
    _save_message(session_id, "model", answer)
