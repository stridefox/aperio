"""
/features/auth/router.py

Router that implements the application's authentication. 
"""

# Importing the necessary modules 
from fastapi import APIRouter, Depends
from fastapi.security import OAuth2PasswordRequestForm
from typing import Annotated

# Importing from local modules 
from core.logging import Logger
from features.auth.services import AuthServices

# Creating a router
auth_router = APIRouter(prefix = "/auth", tags = ["Authentication"])

# Creating a logger for the application 
auth_logger = Logger("auth_logger").initialize_logger()




@auth_router.post("/login")
def login(credentials: Annotated[OAuth2PasswordRequestForm, Depends()]):

    # Calling the service layer to validate the credentials 
    # and return the appropriate outcome
    return AuthServices.login(credentials)
