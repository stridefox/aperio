"""
/features/auth/interfaces.py

Implements the interface with required functionality for the feature.
"""

# Importing the necessary modules 
from pymysql.connections import Connection
from typing import Protocol, runtime_checkable

# Importing from local modules
from core.response_model import ResponseModel
from features.auth.schema.response import TokenResponse

@runtime_checkable
class AuthInterface(Protocol):

    @property
    def purpose(self) -> str:
        """
        Identifies the purpose of the service implementing this interface.
        """
        ...

    def login(self, username: str, password: str, db: Connection, request_id: str) -> ResponseModel[TokenResponse]:
        """
        Collects and validates the login information provided by the user. 
        
        Args: 
            username (str): The username of the user.
            password (str): The password of the user.
            db (Connection): The database connection object.
            request_id (str): The unique request ID for the API call.
        """

    def logout(self, token: str, db: Connection, request_id: str) -> ResponseModel:
        """
        Validates the user's token and implements the logout procedure

        Args: 
            token (str): The token of the user.
            db (Connection): The database connection object.
            request_id (str): The unique request ID for the API call.
        """

    def refresh(self, token: str, db: Connection, request_id: str) -> ResponseModel[TokenResponse]:
        """
        Validates the user's token and returns the refreshed token response.

        Args:
            token (str): The token of the user.
            db (Connection): The database connection object.
            request_id (str): The unique request ID for the API call.
        """