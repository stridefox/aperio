"""
/features/users/schema/input.py

This file contains the input schemas for the users feature.
"""

# Importing the necessary modules
from pydantic import BaseModel, SecretStr, field_validator
from typing import Optional

# Importing from local modules
from features.users.exceptions import InvalidUserType

class UserDetails(BaseModel):
    """
    Collects information about the user. 

    Args: 
        username (str): Provides the username of the user.
        password (SecretStr): Provides the password of the user.
        email (str): Provides the email of the user.
        first_name (str): Provides the first name of the user.
        last_name (str): Provides the last name of the user.
        user_type (str): Provides the user type of the user.
        is_active (bool): Provides the active status of the user.
        role_id (int): Provides the role id of the user.
        supervisor_id (int): Provides the supervisor id of the user.
    """
    username: str 
    password: SecretStr 
    email: str 
    first_name: str 
    last_name: str 
    user_type: str 
    is_active: bool = True
    role_id: int 
    supervisor_id: Optional[int] = None 
    created_by: Optional[int] = None

    @field_validator('user_type')
    @classmethod
    def validate_user_type(cls, v):
        if v not in ['Human', 'AI Agent']:
            raise InvalidUserType()
        return v