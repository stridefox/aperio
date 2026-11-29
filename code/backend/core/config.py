"""
/core/config.py

Defines the application settings, read from environment variables and the
.env file (Pydantic BaseSettings).
"""

# Importing the necessary modules 
from functools import lru_cache
from typing import Literal
from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict

class DatabaseConnectionSettings(BaseSettings):
    """
    Provides database connection settings from environment variables.

    Attributes:
        DB_HOST (str): Database host
        DB_PORT (int): Database port
        DB_USER (str): Database user
        DB_PASSWORD (str): Database password
        DB_NAME (str): Database name
    """
    model_config = SettingsConfigDict(
        env_file=".env", 
        env_file_encoding="utf-8", 
        extra = "ignore"
    )

    DB_HOST: str
    DB_PORT: int
    DB_USER: str
    DB_PASSWORD: str
    DB_NAME: str

class SecuritySettings(BaseSettings):
    """
    Provides security settings from environment variables.
    
    Attributes:
        JWT_SECRET_KEY (str): Secret key for JWT. Must be at least 32
            characters, since short HMAC keys can be brute-forced.
        JWT_ALGORITHM (str): Algorithm for JWT. Only the HMAC algorithms
            (HS256, HS384, HS512) are accepted, so a typo or an unsafe value
            in .env fails at startup instead of weakening verification.
        JWT_EXPIRY_TIME (int): Expiry time for JWT in minutes. Must be positive.
    """
    model_config = SettingsConfigDict(
        env_file=".env", 
        env_file_encoding="utf-8", 
        extra = "ignore"
    )
    
    JWT_SECRET_KEY: str = Field(min_length = 32)
    JWT_ALGORITHM: Literal["HS256", "HS384", "HS512"] = "HS256"
    JWT_EXPIRY_TIME: int = Field(gt = 0)


@lru_cache
def get_security_settings() -> SecuritySettings:
    """
    Returns the security settings, reading them from the environment on the
    first call only.

    Loading them in a function rather than at import time means importing
    core.security doesn't fail when .env is missing (e.g. in tests), and
    tests can clear the cache with get_security_settings.cache_clear().

    Returns:
        SecuritySettings: The cached security settings.
    """
    return SecuritySettings()
