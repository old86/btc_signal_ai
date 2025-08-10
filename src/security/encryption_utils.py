"""
Encryption Utilities Module.

This module provides helper functions for symmetric encryption and decryption
of sensitive data, using the `cryptography` library.
"""
from cryptography.fernet import Fernet, InvalidToken
from typing import Optional

from src.app_core.config import settings
from src.app_core.logger import logger

class EncryptionUtils:
    """
    A wrapper for Fernet symmetric encryption.
    """
    def __init__(self, key: Optional[bytes] = None):
        """
        Initializes the encryption utility.

        Args:
            key: The encryption key. Should be a URL-safe base64-encoded 32-byte key.
                 If not provided, it will be taken from the application settings.
        """
        encryption_key = key or settings.app.get("ENCRYPTION_KEY")
        if not encryption_key:
            raise ValueError("ENCRYPTION_KEY is not configured in settings.")

        try:
            self.fernet = Fernet(encryption_key.encode('utf-8'))
            logger.info("EncryptionUtils initialized successfully.")
        except Exception as e:
            logger.error(f"Failed to initialize Fernet. Is the key a valid base64-encoded 32-byte key? Error: {e}")
            raise

    @staticmethod
    def generate_key() -> str:
        """
        Generates a new Fernet key.
        This should be run once and the key stored securely in your environment config.

        Returns:
            A new URL-safe base64-encoded 32-byte key as a string.
        """
        return Fernet.generate_key().decode('utf-8')

    def encrypt(self, data: str) -> Optional[str]:
        """
        Encrypts a string.

        Args:
            data: The plaintext string to encrypt.

        Returns:
            The encrypted data as a URL-safe base64-encoded string, or None on failure.
        """
        if not isinstance(data, str):
            logger.error("Data to be encrypted must be a string.")
            return None
        try:
            encrypted_data = self.fernet.encrypt(data.encode('utf-8'))
            return encrypted_data.decode('utf-8')
        except Exception as e:
            logger.error(f"Encryption failed: {e}", exc_info=True)
            return None

    def decrypt(self, encrypted_data: str) -> Optional[str]:
        """
        Decrypts an encrypted string.

        Args:
            encrypted_data: The encrypted data string.

        Returns:
            The decrypted plaintext string, or None if decryption fails
            (e.g., due to invalid key or corrupted data).
        """
        if not isinstance(encrypted_data, str):
            logger.error("Data to be decrypted must be a string.")
            return None
        try:
            decrypted_data = self.fernet.decrypt(encrypted_data.encode('utf-8'))
            return decrypted_data.decode('utf-8')
        except InvalidToken:
            logger.error("Decryption failed: Invalid token or key.")
            return None
        except Exception as e:
            logger.error(f"Decryption failed with an unexpected error: {e}", exc_info=True)
            return None

# Example usage:
# if __name__ == '__main__':
#     # 1. Generate a key and save it in your .env file as ENCRYPTION_KEY
#     # print(f"Generated Key: {EncryptionUtils.generate_key()}")
#
#     # Assume the key is loaded via settings
#     # settings.app.ENCRYPTION_KEY = "your_generated_key_here"
#     # crypto = EncryptionUtils()
#
#     # secret_api_key = "my_super_secret_api_key_12345"
#     # encrypted = crypto.encrypt(secret_api_key)
#     # print(f"Original: {secret_api_key}")
#     # print(f"Encrypted: {encrypted}")
#
#     # decrypted = crypto.decrypt(encrypted)
#     # print(f"Decrypted: {decrypted}")
#     # assert decrypted == secret_api_key
