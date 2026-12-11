"""
/core/config.py

Defines the application settings, read from environment variables and the
.env file (Pydantic BaseSettings).
"""

# Importing the necessary modules 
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

class PermissionSettings(BaseSettings):
    """
    Provides the permission ID required by each endpoint, from environment
    variables. Each value is a permission_id in the Permissions table.

    Attributes:
        PERM_CREATE_USER (int): POST /users/add
        PERM_UPDATE_USER_PASSWORD (int): PUT /users/update/password
        PERM_SUSPEND_USER (int): PUT /users/suspend
        PERM_DELETE_USER (int): DELETE /users/remove
        PERM_VIEW_ALL_USERS (int): GET /users/view/all
        PERM_VIEW_USER (int): GET /users/view/{user_id}
        PERM_VIEW_ALL_PERMISSIONS (int): GET /permissions/view/all
        PERM_CREATE_ROLE (int): POST /roles/add
        PERM_VIEW_ALL_ROLES (int): GET /roles/view/all
        PERM_DELETE_ROLE (int): DELETE /roles/delete/{role_id}
        PERM_VIEW_AUDIT_LOGS (int): /audit/... (audit logs and PII policies)
        PERM_VIEW_RESEARCH (int): GET /research/... (projects, members, deliverables)
        PERM_MANAGE_RESEARCH (int): POST/PUT/DELETE /research/... (projects and members)
        PERM_MANAGE_DELIVERABLES (int): POST/PUT/DELETE /research.deliverables/...
        PERM_MANAGE_LITERATURE (int): POST/PUT/DELETE /research/literature/..., /research/authors/..., /research/attribution/...
        PERM_MANAGE_EXPERIMENTS (int): POST/PUT/DELETE /research.experiments/...
    """
    model_config = SettingsConfigDict(
        env_file=".env", 
        env_file_encoding="utf-8", 
        extra = "ignore"
    )

    # Feature: User Management
    PERM_CREATE_USER: int = Field(gt = 0)
    PERM_UPDATE_USER_PASSWORD: int = Field(gt = 0)
    PERM_SUSPEND_USER: int = Field(gt = 0)
    PERM_DELETE_USER: int = Field(gt = 0)
    PERM_VIEW_ALL_USERS: int = Field(gt = 0)
    PERM_VIEW_USER: int = Field(gt = 0)

    # Feature: Permission Management
    PERM_VIEW_ALL_PERMISSIONS: int = Field(gt = 0)

    # Feature: Role Management
    PERM_CREATE_ROLE: int = Field(gt = 0)
    PERM_VIEW_ALL_ROLES: int = Field(gt = 0)
    PERM_DELETE_ROLE: int = Field(gt = 0)

    # Feature: Audit
    PERM_VIEW_AUDIT_LOGS: int = Field(gt = 0)

    # Feature: Research
    PERM_VIEW_RESEARCH: int = Field(gt = 0)
    PERM_MANAGE_RESEARCH: int = Field(gt = 0)
    PERM_MANAGE_DELIVERABLES: int = Field(gt = 0)
    PERM_MANAGE_LITERATURE: int = Field(gt = 0)
    PERM_MANAGE_EXPERIMENTS: int = Field(gt = 0)
