"""
User Profile Management Module.

This module handles user-specific profiles, including their risk appetite,
preferred trading strategies, notification settings, and other personal
configurations that tailor the application's behavior.
"""
from typing import List, Dict, Any, Optional
from pydantic import BaseModel, Field
from enum import Enum

from src.app_core.logger import logger
# from src.database.models import User as UserModel

class RiskAppetite(str, Enum):
    """Enumeration for user risk appetite levels."""
    CONSERVATIVE = "conservative"
    MODERATE = "moderate"
    AGGRESSIVE = "aggressive"

class NotificationType(str, Enum):
    """Enumeration for notification channels."""
    EMAIL = "email"
    SMS = "sms"
    PUSH = "push"

class UserPreferences(BaseModel):
    """Pydantic model for user-tunable preferences."""
    preferred_strategies: List[str] = Field(default_factory=list)
    notification_channels: List[NotificationType] = Field(default_factory=list)
    # e.g., ["trend_following", "mean_reversion"]
    # e.g., ["email", "push"]

class UserProfile(BaseModel):
    """
    Represents a single user's complete trading profile.
    """
    user_id: int
    username: str
    risk_appetite: RiskAppetite = RiskAppetite.MODERATE
    preferences: UserPreferences = Field(default_factory=UserPreferences)
    is_active: bool = True

    class Config:
        orm_mode = True # To allow creating from ORM models


class UserProfileManager:
    """
    Manages the lifecycle and retrieval of user profiles.

    This class acts as an interface between the application logic and the
    database where user profiles are stored.
    """
    _profiles: Dict[int, UserProfile] = {} # In-memory cache for profiles

    @classmethod
    async def load_profiles_from_db(cls):
        """
        Loads all active user profiles from the database into the cache.
        This would be called on application startup.
        """
        logger.info("Loading user profiles from database...")
        # In a real app, this would be a DB query:
        # users = await UserModel.filter(is_active=True).all()
        # for user in users:
        #     profile = UserProfile.from_orm(user)
        #     cls._profiles[user.id] = profile

        # Mock data for demonstration:
        cls._profiles = {
            1: UserProfile(user_id=1, username="john_doe", risk_appetite=RiskAppetite.MODERATE),
            2: UserProfile(user_id=2, username="jane_doe", risk_appetite=RiskAppetite.AGGRESSIVE),
        }
        logger.info(f"Loaded {len(cls._profiles)} user profiles into cache.")

    @classmethod
    def get_profile(cls, user_id: int) -> Optional[UserProfile]:
        """
        Retrieves a user profile from the cache.

        Args:
            user_id: The ID of the user to retrieve.

        Returns:
            A UserProfile object if found, otherwise None.
        """
        logger.debug(f"Retrieving profile for user_id: {user_id}")
        return cls._profiles.get(user_id)

    @classmethod
    async def update_profile(cls, user_id: int, updates: Dict[str, Any]) -> Optional[UserProfile]:
        """
        Updates a user's profile in the cache and persists it to the database.

        Args:
            user_id: The ID of the user to update.
            updates: A dictionary of fields to update.

        Returns:
            The updated UserProfile object, or None if the user was not found.
        """
        profile = cls.get_profile(user_id)
        if not profile:
            logger.warning(f"Attempted to update non-existent user profile for user_id: {user_id}")
            return None

        logger.info(f"Updating profile for user_id: {user_id} with data: {updates}")

        # Update the Pydantic model
        updated_profile = profile.copy(update=updates)

        # In a real app, persist to DB here:
        # await UserModel.filter(id=user_id).update(**updates)

        # Update the cache
        cls._profiles[user_id] = updated_profile

        logger.info(f"Successfully updated profile for user_id: {user_id}")
        return updated_profile

# Example usage (would be in an API endpoint or service layer)
async def example_usage():
    await UserProfileManager.load_profiles_from_db()

    jane = UserProfileManager.get_profile(2)
    if jane:
        logger.info(f"Jane's current risk appetite: {jane.risk_appetite}")

        await UserProfileManager.update_profile(2, {"risk_appetite": RiskAppetite.CONSERVATIVE})

        updated_jane = UserProfileManager.get_profile(2)
        logger.info(f"Jane's new risk appetite: {updated_jane.risk_appetite}")
