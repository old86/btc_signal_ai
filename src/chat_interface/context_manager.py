"""
Conversation Context Management Module.

This module is responsible for managing the conversation history for each user
to maintain context during a chat session.
"""
from typing import List, Dict
from collections import deque

from src.app_core.logger import logger

class ContextManager:
    """
    Manages the conversational history for a single user session.
    """
    def __init__(self, user_id: int, max_history_length: int = 20):
        """
        Initializes the ContextManager.

        Args:
            user_id: The ID of the user whose context is being managed.
            max_history_length: The maximum number of conversational turns
                                (user + assistant) to keep in memory.
        """
        self.user_id = user_id
        # A deque is efficient for adding/removing from both ends
        self.history: deque[Dict[str, str]] = deque(maxlen=max_history_length)
        self._add_system_prompt()
        logger.info(f"ContextManager initialized for user_id: {self.user_id} with max length {max_history_length}.")

    def _add_system_prompt(self):
        """Adds a system-level prompt to guide the AI's behavior."""
        system_prompt = {
            "role": "system",
            "content": (
                "You are StockAI_Trader's assistant, a helpful and knowledgeable AI "
                "specializing in finance, stock markets, and trading strategies. "
                "You should be professional, concise, and provide data-driven insights. "
                "Do not give direct financial advice."
            )
        }
        self.history.append(system_prompt)

    def add_message(self, role: str, content: str):
        """
        Adds a new message to the conversation history.

        Args:
            role: The role of the message sender ('user' or 'assistant').
            content: The text content of the message.
        """
        if role not in ["user", "assistant"]:
            logger.warning(f"Invalid message role '{role}' provided. Ignoring.")
            return

        message = {"role": role, "content": content}
        self.history.append(message)
        logger.debug(f"Added message to context for user {self.user_id}: Role={role}")

    def get_history(self) -> List[Dict[str, str]]:
        """
        Retrieves the current conversation history.

        Returns:
            A list of message dictionaries, ready to be sent to an LLM API.
        """
        return list(self.history)

    def clear_history(self):
        """
        Clears the conversation history, keeping only the system prompt.
        """
        self.history.clear()
        self._add_system_prompt()
        logger.info(f"Conversation history cleared for user {self.user_id}.")

    def get_full_text(self) -> str:
        """
        Returns the entire conversation as a single string.
        """
        return "\n".join(f"{msg['role'].title()}: {msg['content']}" for msg in self.history)
