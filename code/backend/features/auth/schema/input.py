"""
/features/auth/schema/input.py

Provides the input models needed for authentication
"""

# Importing the necessary modules 
from pydantic import BaseModel
from typing import Literal

class UserInformation(BaseModel):
    """
    Collects information about the user

    Args:
        user_id (int): Stores the ID of the user.
        username (str): Stores the username of the user.
        user_type (Literal): Stores the identity of the user (Human or AI).
        role_id (int): Stores the role information of the user.
    """
    user_id: int
    username: str
    user_type: Literal["Human", "AI Agent"] = "Human"
    role_id: int 
