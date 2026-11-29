"""
/features/auth/interfaces.py

Implements the interface with required functionality for the feature.
"""

# Importing the necessary modules 
from fastapi import Depends
from fastapi.security import OAuth2PasswordRequestForm
from typing import Annotated, Protocol, runtime_checkable

# Importing from local modules 
from core.security import JWTManager
from features.auth.schema import response

@runtime_checkable
class AuthInterface(Protocol):

    def login(credentials: Annotated[OAuth2PasswordRequestForm, Depends()]):
        """
        Collects and validates the login information provided by the user. 
        
        Args: 
            credentials (Annotated[OAuth2PasswordRequestForm, Depends()]): Collects the login creentials and validates it. 
        """

    def logout(token: str):
        """
        Validates the user's token and implements the logout procedure

        Args: 
            token (str): The token of the user.
        """