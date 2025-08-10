"""
Chatbot Core Logic Module.

This module contains the main Chatbot class that orchestrates the entire
conversational flow.
"""
from typing import Dict, Any, Optional, List

from src.app_core.logger import logger
from .llm_integrations import OpenAIClient # Default client
from .context_manager import ContextManager
# from .recommendation_agent import RecommendationAgent
# from .conversation_logger import ConversationLogger

class Chatbot:
    """
    The core chatbot class that handles user interactions.
    """
    def __init__(self, user_id: int):
        """
        Initializes the Chatbot for a specific user.

        Args:
            user_id: The ID of the user interacting with the chatbot.
        """
        self.user_id = user_id
        self.llm_client = OpenAIClient() # Can be made configurable
        self.context = ContextManager(user_id)
        # self.reco_agent = RecommendationAgent(user_id)
        # self.convo_logger = ConversationLogger(user_id)
        logger.info(f"Chatbot instance created for user_id: {self.user_id}")

    async def get_response(self, user_message: str) -> str:
        """
        Processes a user's message and returns the chatbot's response.

        Args:
            user_message: The message sent by the user.

        Returns:
            The chatbot's response as a string.
        """
        logger.debug(f"User {self.user_id} said: '{user_message}'")

        # 1. Add user message to context
        self.context.add_message(role="user", content=user_message)

        # 2. (Optional) Intent recognition to route to a specific agent
        # if self._is_recommendation_query(user_message):
        #     response_content = await self.reco_agent.handle(user_message)
        # else:
        #     # 3. Default to general LLM completion
        #     conversation_history = self.context.get_history()
        #     response_content = await self.llm_client.get_chat_completion(messages=conversation_history)

        # Simplified logic for skeleton:
        conversation_history = self.context.get_history()
        response_content = await self.llm_client.get_chat_completion(messages=conversation_history)

        if not response_content:
            response_content = "I'm sorry, I'm having trouble connecting to my brain right now. Please try again later."

        # 4. Add assistant response to context
        self.context.add_message(role="assistant", content=response_content)

        # 5. Log the conversation turn
        # await self.convo_logger.log_turn(user_message, response_content)

        logger.debug(f"Chatbot response for user {self.user_id}: '{response_content}'")
        return response_content

    def _is_recommendation_query(self, message: str) -> bool:
        """A simple heuristic to detect if a query is for a recommendation."""
        keywords = ["recommend", "trending", "what stocks", "suggest"]
        return any(keyword in message.lower() for keyword in keywords)
