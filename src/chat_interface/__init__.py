"""
Chat Interface Package.

This package contains all modules related to the natural language chat
interface, including the core chatbot logic, LLM integrations, and
specialized agents.
"""
# This file makes the 'chat_interface' directory a Python package.

from .chatbot_core import Chatbot
from .context_manager import ContextManager
from .recommendation_agent import RecommendationAgent
from .learning_agent import LearningAgent
from .conversation_logger import ConversationLogger
from .llm_integrations import OpenAIClient, GeminiClient, CustomLLMClient
