"""
/features/users/interfaces.py

This file contains the interfaces for the users feature.
"""

# Importing the necessary modules 
from fastapi import Depends
from pymysql.connections import Connection
from pydantic import SecretStr
from typing import Annotated, Protocol, runtime_checkable

# Importing from local modules
from core.response_model import ResponseModel
from core.security import JWTManager
from features.auth.schema.input import UserInformation
from features.users.schema.input import UserDetails

# Creating an instance of the JWTManager class
jwt_manager = JWTManager()

@runtime_checkable
class UserInterface(Protocol):

    @property
    def purpose(self) -> str:
        """
        Identifies the purpose of the service implementing this interface.
        """
        ...

    def update_user_password(
        self,
        user_id: int,
        new_password: Annotated[SecretStr, "The new password of the user"],
        db: Connection,
        request_id: str,
        user_info: UserInformation = Depends(jwt_manager.decode_jwt_token),
    ) -> ResponseModel[None]:
        """
        Updates the password of the user.
        
        Args:
            user_id (int): The ID of the user.
            new_password (Annotated[SecretStr, "The new password of the user"]): The new password of the user.
            db (Connection): The database connection.
            request_id (str): The request ID.
            user_info (UserInformation): The user information.
        
        Returns:
            ResponseModel[None]: The response model.
        """
        
    def add_new_user(
        self,
        user_details: UserDetails,
        db: Connection,
        request_id: str,
        user_info: UserInformation = Depends(jwt_manager.decode_jwt_token),
    ) -> ResponseModel[None]:
        """
        Adds a new user to the system.
        
        Args:
            user_details (UserDetails): The details of the user.
            db (Connection): The database connection.
            request_id (str): The request ID.
            user_info (UserInformation): The user information.
        
        Returns:
            ResponseModel[None]: The response model.
        """

    def delete_user(
        self,
        user_id: int,
        db: Connection,
        request_id: str,
        user_info: UserInformation = Depends(jwt_manager.decode_jwt_token),
    ) -> ResponseModel[None]:
        """
        Deletes a user from the system.
        
        Args:
            user_id (int): The ID of the user.
            db (Connection): The database connection.
            request_id (str): The request ID.
            user_info (UserInformation): The user information.
        
        Returns:
            ResponseModel[None]: The response model.
        """

    def view_single_user(
        self,
        user_id: int,
        db: Connection,
        request_id: str,
        user_info: UserInformation = Depends(jwt_manager.decode_jwt_token),
    ) -> ResponseModel[UserDetails]:
        """
        Views a single user from the system.
        
        Args:
            user_id (int): The ID of the user.
            db (Connection): The database connection.
            request_id (str): The request ID.
            user_info (UserInformation): The user information.
        
        Returns:
            ResponseModel[UserDetails]: The response model.
        """

    def view_all_users(
        self,
        filter_by: dict,
        db: Connection,
        request_id: str,
        skip: int = 0,
        limit: int = 15,
        user_info: UserInformation = Depends(jwt_manager.decode_jwt_token),
    ) -> ResponseModel[list[UserDetails]]:
        """
        Views all users from the system.
        
        Args:
            filter_by (dict): The filter to apply.
            db (Connection): The database connection.
            request_id (str): The request ID.
            skip (int): The number of users to skip.
            limit (int): The number of users to return.
            user_info (UserInformation): The user information.
        
        Returns:
            ResponseModel[list[UserDetails]]: The response model.
        """
