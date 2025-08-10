"""
StockAI_Trader Application Configuration.

This module manages all application settings, loading them from environment
variables and/or a .env file. This approach keeps sensitive information
and environment-specific settings out of the source code.
"""
from typing import Optional
from pydantic_settings import BaseSettings, SettingsConfigDict

class DatabaseSettings(BaseSettings):
    """Database connection settings."""
    DB_USER: str = "user"
    DB_PASSWORD: str = "password"
    DB_HOST: str = "localhost"
    DB_PORT: int = 5432
    DB_NAME: str = "stockai_trader"

    @property
    def database_url(self) -> str:
        """Constructs the full database connection URL."""
        # Using asyncpg for PostgreSQL as an example
        return f"postgresql+asyncpg://{self.DB_USER}:{self.DB_PASSWORD}@{self.DB_HOST}:{self.DB_PORT}/{self.DB_NAME}"

    model_config = SettingsConfigDict(env_prefix='DB_')


class ApiKeySettings(BaseSettings):
    """Settings for external API keys."""
    ALPHA_VANTAGE_API_KEY: Optional[str] = None
    NEWS_API_KEY: Optional[str] = None
    OPENAI_API_KEY: Optional[str] = None
    GEMINI_API_KEY: Optional[str] = None
    # Add other external API keys here

    model_config = SettingsConfigDict(env_prefix='API_')


class AppSettings(BaseSettings):
    """General application settings."""
    APP_NAME: str = "StockAI_Trader"
    APP_VERSION: str = "0.1.0"
    APP_DESCRIPTION: str = "AI-Powered Algorithmic Trading Platform"
    DEBUG_MODE: bool = False
    LOG_LEVEL: str = "INFO"
    SECRET_KEY: str = "a_very_secret_key_that_should_be_changed" # For JWT, etc.

    # Algorithm for JWT token signing
    JWT_ALGORITHM: str = "HS256"
    # Access token expiration time in minutes
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30


class Settings(BaseSettings):
    """Main settings object that aggregates all other settings."""
    app: AppSettings = AppSettings()
    database: DatabaseSettings = DatabaseSettings()
    api_keys: ApiKeySettings = ApiKeySettings()

    # This model_config allows loading from a single .env file for all sub-models
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding='utf-8',
        env_nested_delimiter='__',
        extra='ignore'
    )


# A single, importable instance of the settings
settings = Settings()
