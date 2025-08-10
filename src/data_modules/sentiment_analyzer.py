"""
Sentiment Analysis Module.

This module provides a unified interface for performing sentiment analysis
on textual data. It can be configured to use either an external API service
or a locally-hosted model.
"""
from typing import List, Dict, Any, Optional
from enum import Enum

from src.app_core.logger import logger
from src.data_modules.connectors import SentimentAPIConnector
# from transformers import pipeline # For local model

class SentimentModelType(str, Enum):
    """Enum to select the sentiment analysis model type."""
    EXTERNAL_API = "external_api"
    LOCAL_TRANSFORMER = "local_transformer"

class SentimentResult(BaseModel):
    """A Pydantic model for a structured sentiment analysis result."""
    label: str  # e.g., 'positive', 'negative', 'neutral'
    score: float # Confidence score (0.0 to 1.0)

class SentimentAnalyzer:
    """
    Performs sentiment analysis on text using a configurable backend.
    """
    def __init__(self, model_type: SentimentModelType = SentimentModelType.EXTERNAL_API):
        """
        Initializes the SentimentAnalyzer.

        Args:
            model_type: The type of model to use for analysis.
        """
        self.model_type = model_type
        self.client = None

        if self.model_type == SentimentModelType.EXTERNAL_API:
            self.client = SentimentAPIConnector()
            logger.info("SentimentAnalyzer initialized with External API backend.")
        elif self.model_type == SentimentModelType.LOCAL_TRANSFORMER:
            # This requires the 'transformers' library from Hugging Face.
            # It will download the model on first use.
            # self.client = pipeline(
            #     "sentiment-analysis",
            #     model="distilbert-base-uncased-finetuned-sst-2-english"
            # )
            logger.info("SentimentAnalyzer initialized with Local Transformer backend (mocked).")
        else:
            raise ValueError(f"Unsupported sentiment model type: {model_type}")

    async def analyze(self, texts: List[str]) -> List[Optional[SentimentResult]]:
        """
        Analyzes a batch of texts and returns their sentiment.

        Args:
            texts: A list of strings to analyze.

        Returns:
            A list of SentimentResult objects, with None for any that failed.
        """
        if not texts:
            return []

        logger.debug(f"Analyzing sentiment for {len(texts)} texts using {self.model_type.value}.")

        if self.model_type == SentimentModelType.EXTERNAL_API:
            results = await self.client.analyze_sentiment_batch(texts)
            # Parse the raw results from the API into our structured model
            return self._parse_api_results(results)

        elif self.model_type == SentimentModelType.LOCAL_TRANSFORMER:
            # The local pipeline call is synchronous, so it would need to be
            # run in an executor in a truly async application.
            # results = self.client(texts)
            # return self._parse_local_results(results)

            # Mock implementation
            return [SentimentResult(label='neutral', score=0.9) for _ in texts]

    def _parse_api_results(self, results: List[Dict[str, Any]]) -> List[Optional[SentimentResult]]:
        """Parses results from the external API connector."""
        if not results:
            return []

        parsed = []
        for res in results:
            try:
                parsed.append(SentimentResult(**res))
            except Exception as e:
                logger.warning(f"Failed to parse sentiment API result: {res}. Error: {e}")
                parsed.append(None)
        return parsed

    def _parse_local_results(self, results: List[Dict[str, Any]]) -> List[SentimentResult]:
        """Parses results from a local Hugging Face pipeline."""
        # The output format of Hugging Face pipelines is typically a list of dicts
        # like {'label': 'POSITIVE', 'score': 0.999}. We just need to lowercase the label.
        return [
            SentimentResult(label=res['label'].lower(), score=res['score'])
            for res in results
        ]

    async def close(self):
        """Closes any underlying clients."""
        if self.model_type == SentimentModelType.EXTERNAL_API and self.client:
            await self.client.close()
        logger.info("SentimentAnalyzer resources closed.")

# Pydantic import for the model
from pydantic import BaseModel
