"""
/features/auth/services.py

Implements the service layer for the auth feature.
"""

# Importing the necessary modules 
from fastapi import Depends
from fastapi.security import OAuth2PasswordRequestForm
from typing import Annotated

class AuthService: 

    def login(credentials: Annotated[OAuth2PasswordRequestForm, Depends()]):
        pass
        

    def logout(token: str):
        pass