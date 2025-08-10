"""
LLM Integration for a Custom or Self-Hosted Model.

This module provides a client for interacting with a custom LLM endpoint.
This is a template that can be adapted to any internal or private model API.
"""
import httpx
from typing import List, Dict, Optional

from src.app_core.config import settings
from src.app_core.logger import logger

class CustomLLMClient:
    """
    An asynchronous client for a custom LLM API.
    """
    def __init__(self, api_base_url: Optional[str] = None, api_key: Optional[str] = None):
        """
        Initializes the client for the custom LLM.

        Args:
            api_base_url: The base URL of the custom LLM service.
            api_key: The API key, if required for authentication.
        """
        self.base_url = api_base_url or settings.api_keys.get("CUSTOM_LLM_URL")
        self.api_key = api_key or settings.api_keys.get("CUSTOM_LLM_API_KEY")

        if not self.base_url:
            raise ValueError("Custom LLM API base URL is not configured.")

        headers = {}
        if self.api_key:
            headers["Authorization"] = f"Bearer {self.api_key}"

        self.client = httpx.AsyncClient(base_url=self.base_url, headers=headers, timeout=120.0)
        logger.info(f"CustomLLMClient initialized for base URL: {self.base_url}")

    async def get_chat_completion(
        self,
        messages: List[Dict[str, str]],
        model: str = "custom-model-v1",
        **kwargs, # To accept other custom parameters
    ) -> Optional[str]:
        """
        Gets a chat completion from the custom model.

        Args:
            messages: A list of message dictionaries.
            model: The specific model identifier to use.
            **kwargs: Any other parameters the custom API might accept.

        Returns:
            The content of the model's reply, or None on error.
        """
        logger.debug(f"Requesting chat completion from custom model: {model}")

        # The payload structure will depend entirely on the custom API's specification.
        # We assume a structure similar to OpenAI's for this skeleton.
        payload = {
            "model": model,
            "messages": messages,
            **kwargs
        }

        try:
            # The endpoint name '/v1/chat/completions' is a placeholder.
            response = await self.client.post("/v1/chat/completions", json=payload)
            response.raise_for_status()

            data = response.json()

            # The response structure also depends on the custom API.
            # We assume a similar structure to OpenAI's.
            if "choices" in data and data["choices"]:
                message_content = data["choices"][0].get("message", {}).get("content")
                if message_content:
                    logger.debug("Successfully received chat completion from custom LLM.")
                    return message_content.strip()

            logger.warning(f"Custom LLM response was not in the expected format: {data}")
            return None

        except httpx.HTTPStatusError as e:
            logger.error(f"HTTP error occurred while calling Custom LLM API: {e.response.status_code} - {e.response.text}")
            return None
        except httpx.RequestError as e:
            logger.error(f"Request error occurred while calling Custom LLM API: {e}")
            return None
        except Exception as e:
            logger.error(f"An unexpected error occurred in CustomLLMClient: {e}", exc_info=True)
            return None

    async def close(self):
        """Closes the underlying HTTP client."""
        await self.client.aclose()
        logger.info("CustomLLMClient client closed.")
