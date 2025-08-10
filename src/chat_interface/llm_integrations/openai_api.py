"""
LLM Integration for OpenAI Models.

This module provides a client for interacting with OpenAI's API, specifically
for models like GPT-4, GPT-3.5-turbo, etc.
"""
import openai
from typing import List, Dict, Optional

from src.app_core.config import settings
from src.app_core.logger import logger

class OpenAIClient:
    """
    An asynchronous client for the OpenAI API.
    """
    def __init__(self, api_key: Optional[str] = None):
        self.api_key = api_key or settings.api_keys.OPENAI_API_KEY
        if not self.api_key:
            raise ValueError("OpenAI API key is not configured.")

        self.async_client = openai.AsyncOpenAI(api_key=self.api_key)
        logger.info("OpenAIClient initialized.")

    async def get_chat_completion(
        self,
        messages: List[Dict[str, str]],
        model: str = "gpt-4-turbo",
        max_tokens: int = 1500,
        temperature: float = 0.7,
    ) -> Optional[str]:
        """
        Gets a chat completion from an OpenAI model.

        Args:
            messages: A list of message dictionaries, following the OpenAI format
                      (e.g., [{'role': 'user', 'content': 'Hello!'}]).
            model: The model to use for the completion.
            max_tokens: The maximum number of tokens to generate.
            temperature: The sampling temperature (creativity vs. determinism).

        Returns:
            The content of the assistant's reply, or None on error.
        """
        logger.debug(f"Requesting chat completion from OpenAI model: {model}")
        try:
            response = await self.async_client.chat.completions.create(
                model=model,
                messages=messages,
                max_tokens=max_tokens,
                temperature=temperature,
                n=1,
                stop=None,
            )

            if response.choices:
                message_content = response.choices[0].message.content
                logger.debug("Successfully received chat completion from OpenAI.")
                return message_content.strip()
            else:
                logger.warning("OpenAI response contained no choices.")
                return None

        except openai.APIError as e:
            logger.error(f"OpenAI API Error: {e.status_code} - {e.response}", exc_info=True)
            return None
        except Exception as e:
            logger.error(f"An unexpected error occurred while calling OpenAI API: {e}", exc_info=True)
            return None

    async def get_embedding(
        self,
        text: str,
        model: str = "text-embedding-3-small"
    ) -> Optional[List[float]]:
        """
        Generates a vector embedding for a given text.
        Useful for semantic search or RAG (Retrieval-Augmented Generation).

        Args:
            text: The input text.
            model: The embedding model to use.

        Returns:
            A list of floats representing the embedding, or None on error.
        """
        logger.debug(f"Requesting embedding from OpenAI model: {model}")
        try:
            response = await self.async_client.embeddings.create(
                input=[text],
                model=model
            )
            if response.data:
                return response.data[0].embedding
            else:
                logger.warning("OpenAI embedding response contained no data.")
                return None

        except openai.APIError as e:
            logger.error(f"OpenAI API Error during embedding: {e.status_code} - {e.response}", exc_info=True)
            return None
        except Exception as e:
            logger.error(f"An unexpected error occurred while getting embedding: {e}", exc_info=True)
            return None
