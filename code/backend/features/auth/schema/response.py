"""
/features/auth/schema/response.py

Implements the response model for the auth feature
"""

# Importing the necessary modules 
from pydantic import BaseModel
from typing import List, Optional

class TokenResponse(BaseModel):
    """
    Stores the token utilized by the user. 

    Args:
        token_type (str): Stores the type of the token.
        access_token (str): Stores the unique token of the user.
    """
    
    token_type: str
    access_token: str

class CurrentUserResponse(BaseModel):
    username: str
    user_type: str
    role_id: int
    role_title: Optional[str] = None
    permissions: List[str] = []
