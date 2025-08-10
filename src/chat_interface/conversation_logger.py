"""
Conversation Logging Module.

This module is responsible for creating a permanent, structured log of all
conversations for auditing, debugging, and analysis.
"""
import uuid
from typing import Dict, Any, List
from datetime import datetime

from src.app_core.logger import logger
# from src.database.models import ConversationLog

class ConversationLogger:
    """
    Logs conversation turns to a persistent storage.
    """
    def __init__(self, user_id: int):
        """
        Initializes the logger for a user's session.

        Args:
            user_id: The ID of the user in the conversation.
        """
        self.user_id = user_id
        self.conversation_id = str(uuid.uuid4()) # Generate a unique ID for this conversation
        self.turn_id = 0
        logger.info(f"ConversationLogger started for user {self.user_id} with convo_id: {self.conversation_id}")

    async def log_turn(
        self,
        user_message: str,
        assistant_message: str,
        metadata: Dict[str, Any] = None
    ):
        """
        Logs a single turn of the conversation (user message + assistant response).

        Args:
            user_message: The message sent by the user.
            assistant_message: The response from the chatbot.
            metadata: Any additional metadata to log (e.g., model used, latency).
        """
        self.turn_id += 1
        log_entry = {
            "conversation_id": self.conversation_id,
            "turn_id": self.turn_id,
            "user_id": self.user_id,
            "timestamp": datetime.utcnow().isoformat(),
            "user_message": user_message,
            "assistant_message": assistant_message,
            "metadata": metadata or {},
        }

        try:
            # In a real application, this would write to a database or a
            # dedicated logging service (like ELK stack, Datadog, etc.).
            # await ConversationLog.create(**log_entry)

            # For this skeleton, we'll just log it to the main logger.
            logger.info(f"CONVERSATION_LOG: {log_entry}")

        except Exception as e:
            logger.error(f"Failed to log conversation turn: {e}", exc_info=True)

    def get_conversation_id(self) -> str:
        """Returns the unique ID for the current conversation."""
        return self.conversation_id
