"""
License and Subscription Management Module.

This module handles the logic for managing user licenses, subscription tiers,
and feature access. It works in conjunction with the payment processor and
the RBAC system.
"""
from datetime import datetime, timedelta
from typing import Optional
from enum import Enum

from src.app_core.logger import logger
# from src.database.models import User, License
# from src.database.db_session import get_db

class LicenseTier(str, Enum):
    """Enumeration of available subscription/license tiers."""
    FREE = "free"
    STANDARD = "standard"
    PREMIUM = "premium"
    ENTERPRISE = "enterprise"

class LicenseManager:
    """
    Manages user licenses and subscription status.
    """

    @staticmethod
    async def get_user_license(user_id: int) -> Optional[dict]:
        """
        Retrieves the current license information for a user.
        In a real app, this would fetch a `License` model from the database.

        Args:
            user_id: The ID of the user.

        Returns:
            A dictionary representing the license, or None if not found.
        """
        logger.debug(f"Fetching license for user {user_id}.")
        # Mock database call
        # license = await License.filter(user_id=user_id).first()
        # if license:
        #     return {"tier": license.tier, "expires_at": license.expires_at}

        # Mock response for a user with a premium license
        if user_id == 1:
            return {
                "tier": LicenseTier.PREMIUM,
                "expires_at": datetime.utcnow() + timedelta(days=30)
            }
        return {"tier": LicenseTier.FREE, "expires_at": None}

    @staticmethod
    async def has_feature_access(user_id: int, feature_name: str) -> bool:
        """
        Checks if a user has access to a specific feature based on their license.

        Args:
            user_id: The ID of the user.
            feature_name: The name of the feature to check.

        Returns:
            True if the user has access, False otherwise.
        """
        license_info = await LicenseManager.get_user_license(user_id)
        if not license_info:
            return False

        tier = license_info["tier"]

        # Define feature access rules per tier
        feature_map = {
            "advanced_charting": [LicenseTier.STANDARD, LicenseTier.PREMIUM],
            "realtime_data": [LicenseTier.STANDARD, LicenseTier.PREMIUM],
            "custom_strategies": [LicenseTier.PREMIUM],
            "api_access": [LicenseTier.PREMIUM]
        }

        has_access = tier in feature_map.get(feature_name, [])
        logger.debug(f"Access check for user {user_id} on feature '{feature_name}': {'Granted' if has_access else 'Denied'}")
        return has_access

    @staticmethod
    async def activate_license(user_id: int, tier: LicenseTier, duration_days: int = 30):
        """
        Activates or updates a user's license.
        This would typically be called after a successful payment.

        Args:
            user_id: The ID of the user.
            tier: The license tier to activate.
            duration_days: The number of days the license is valid for.
        """
        logger.info(f"Activating license tier '{tier.value}' for user {user_id} for {duration_days} days.")

        expires_at = datetime.utcnow() + timedelta(days=duration_days)

        # In a real app, you would update or create a License record in the DB.
        # await License.update_or_create(
        #     user_id=user_id,
        #     defaults={"tier": tier, "expires_at": expires_at}
        # )

        logger.info(f"License for user {user_id} successfully updated. Expires at {expires_at.isoformat()}.")

    @staticmethod
    async def check_and_deactivate_expired_licenses():
        """
        A maintenance task to find and deactivate expired licenses.
        This could be run as a scheduled job.
        """
        logger.info("Running job to deactivate expired licenses...")
        # In a real app, this would be a DB query:
        # expired_licenses = await License.filter(
        #     tier__not=LicenseTier.FREE,
        #     expires_at__lt=datetime.utcnow()
        # ).all()
        # for license in expired_licenses:
        #     logger.info(f"Deactivating license for user {license.user_id}.")
        #     await license.update(tier=LicenseTier.FREE, expires_at=None)
        logger.info("Expired license check complete.")
