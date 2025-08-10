"""
LLM Integration for Google Gemini Models.

This module provides a client for interacting with Google's Generative AI API,
specifically for the Gemini family of models.
"""
import google.generativeai as genai
from typing import List, Dict, Optional

from src.app_core.config import settings
from src.app_core.logger import logger

class GeminiClient:
    """
    An asynchronous client for the Google Gemini API.
    """
    def __init__(self, api_key: Optional[str] = None):
        self.api_key = api_key or settings.api_keys.GEMINI_API_KEY
        if not self.api_key:
            raise ValueError("Google Gemini API key is not configured.")

        # Configure the Google AI client
        genai.configure(api_key=self.api_key)
        logger.info("GeminiClient initialized.")

    async def get_chat_response(
        self,
        messages: List[Dict[str, str]],
        model_name: str = "gemini-1.5-flash",
    ) -> Optional[str]:
        """
        Gets a chat response from a Gemini model.

        Args:
            messages: A list of message dictionaries. Note: The Gemini API has a
                      slightly different format (e.g., 'user'/'model' roles)
                      which we will adapt to.
            model_name: The model to use for the completion.

        Returns:
            The content of the model's reply, or None on error.
        """
        logger.debug(f"Requesting chat response from Gemini model: {model_name}")
        try:
            model = genai.GenerativeModel(model_name)

            # The Gemini API expects a slightly different message format.
            # We need to adapt our internal format to theirs.
            # For simplicity, we'll assume the last message is from the user.
            # A real implementation would handle a full conversation history.
            last_user_message = next((m['content'] for m in reversed(messages) if m['role'] == 'user'), None)

            if not last_user_message:
                logger.error("No user message found to send to Gemini.")
                return None

            response = await model.generate_content_async(last_user_message)

            if response.text:
                logger.debug("Successfully received chat response from Gemini.")
                return response.text.strip()
            else:
                logger.warning("Gemini response contained no text.")
                return None

        except Exception as e:
            logger.error(f"An unexpected error occurred while calling Gemini API: {e}", exc_info=True)
            return None

    async def get_embedding(
        self,
        text: str,
        model_name: str = "models/embedding-001"
    ) -> Optional[List[float]]:
        """
        Generates a vector embedding for a given text using a Gemini model.

        Args:
            text: The input text.
            model_name: The embedding model to use.

        Returns:
            A list of floats representing the embedding, or None on error.
        """
        logger.debug(f"Requesting embedding from Gemini model: {model_name}")
        try:
            result = await genai.embed_content_async(
                model=model_name,
                content=text,
                task_type="retrieval_document"
            )
            return result['embedding']

        except Exception as e:
            logger.error(f"An unexpected error occurred while getting Gemini embedding: {e}", exc_info=True)
            return None
