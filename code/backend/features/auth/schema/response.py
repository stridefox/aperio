"""
/features/auth/schema/response.py

Implements the response model for the auth feature
"""

# Importing the necessary modules 
from pydantic import BaseModel

class TokenResponse(BaseModel):
    """
    Stores the token utilized by the user. 

    Args:
        token_type (str): Stores the type of the token.
        access_token (str): Stores the unique token of the user.
    """
    
    token_type: str
    access_token: str 