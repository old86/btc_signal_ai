"""
Two-Factor Authentication (2FA) Module.

This module handles all operations related to Time-Based One-Time Passwords
(TOTP) for 2FA, using the `pyotp` library.

Responsibilities:
- Generating a new 2FA secret for a user.
- Creating a provisioning URI to be displayed as a QR code.
- Verifying a user-submitted OTP.
"""
import pyotp
from typing import Optional

from src.app_core.config import settings
from src.app_core.logger import logger
# from src.database.models import User

class TwoFactorAuthManager:
    """
    Manages 2FA operations for users.
    """
    def __init__(self, issuer_name: str = settings.app.APP_NAME):
        """
        Initializes the 2FA manager.

        Args:
            issuer_name: The name of the issuer to be displayed in the
                         authenticator app (e.g., Google Authenticator).
        """
        self.issuer_name = issuer_name

    def generate_secret(self) -> str:
        """
        Generates a new base32 encoded secret key for 2FA.
        This key should be stored securely, associated with the user.
        """
        secret = pyotp.random_base32()
        logger.info("Generated new 2FA secret.")
        return secret

    def get_provisioning_uri(self, username: str, secret: str) -> str:
        """
        Generates a provisioning URI for the user's authenticator app.
        This URI can be converted into a QR code for easy scanning.

        Args:
            username: The user's username or email.
            secret: The user's unique 2FA secret key.

        Returns:
            The TOTP provisioning URI.
        """
        uri = pyotp.totp.TOTP(secret).provisioning_uri(
            name=username,
            issuer_name=self.issuer_name
        )
        logger.info(f"Generated provisioning URI for user '{username}'.")
        return uri

    def verify_otp(self, secret: str, otp: str) -> bool:
        """
        Verifies a Time-Based One-Time Password (TOTP).

        Args:
            secret: The user's stored 2FA secret key.
            otp: The one-time password submitted by the user.

        Returns:
            True if the OTP is valid, False otherwise.
        """
        totp = pyotp.TOTP(secret)
        is_valid = totp.verify(otp)

        if is_valid:
            logger.info("2FA OTP verification successful.")
        else:
            logger.warning("2FA OTP verification failed.")

        return is_valid

# --- Example Usage ---
def example_2fa_setup_and_verification():
    """Demonstrates the flow of setting up and verifying 2FA."""
    manager = TwoFactorAuthManager()

    # 1. When a user wants to enable 2FA:
    user_email = "test@example.com"
    user_secret = manager.generate_secret()
    # Store `user_secret` in the database for this user.

    # 2. Show this URI as a QR code to the user.
    provisioning_uri = manager.get_provisioning_uri(user_email, user_secret)
    logger.info(f"Scan this URI (as a QR code) in your authenticator app: {provisioning_uri}")

    # 3. When the user logs in and needs to provide an OTP:
    #    (Simulate getting the OTP from an authenticator app)
    totp_instance = pyotp.TOTP(user_secret)
    current_otp = totp_instance.now()
    logger.info(f"Simulating user submitting OTP: {current_otp}")

    # 4. Verify the submitted OTP.
    is_verified = manager.verify_otp(secret=user_secret, otp=current_otp)
    logger.info(f"OTP verification result: {is_verified}")

    # 5. Test with a wrong OTP
    wrong_otp = "123456"
    logger.info(f"Simulating user submitting wrong OTP: {wrong_otp}")
    is_verified = manager.verify_otp(secret=user_secret, otp=wrong_otp)
    logger.info(f"Wrong OTP verification result: {is_verified}")

# if __name__ == "__main__":
#     example_2fa_setup_and_verification()
