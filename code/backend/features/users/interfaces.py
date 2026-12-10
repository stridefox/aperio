"""
/features/users/interfaces.py

This file contains the interfaces for the users feature.
"""

# Importing the necessary modules 
from pymysql.connections import Connection
from pydantic import SecretStr
from typing import Annotated, Optional, Protocol, runtime_checkable

# Importing from local modules
from core.response_model import ResponseModel
from features.users.schema.input import UserDetails
from features.users.schema.response import UserResponse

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
        actor_username: str,
        db: Connection,
        request_id: str,
    ) -> ResponseModel[UserResponse]:
        """
        Updates the password of the user.
        
        Args:
            user_id (int): The ID of the user.
            new_password (Annotated[SecretStr, "The new password of the user"]): The new password of the user.
            actor_username (str): The username of the logged-in user making the change.
            db (Connection): The database connection.
            request_id (str): The request ID.
        
        Returns:
            ResponseModel[UserResponse]: The response model.
        """
        
    def add_new_user(
        self,
        user_details: UserDetails,
        actor_username: str,
        db: Connection,
        request_id: str,
    ) -> ResponseModel[UserResponse]:
        """
        Adds a new user to the system.
        
        Args:
            user_details (UserDetails): The details of the user.
            actor_username (str): The username of the logged-in user creating the user.
            db (Connection): The database connection.
            request_id (str): The request ID.
        
        Returns:
            ResponseModel[UserResponse]: The response model.
        """

    def delete_user(
        self,
        user_id: int,
        db: Connection,
        request_id: str,
    ) -> ResponseModel[UserResponse]:
        """
        Deletes a user from the system.
        
        Args:
            user_id (int): The ID of the user.
            db (Connection): The database connection.
            request_id (str): The request ID.
        
        Returns:
            ResponseModel[UserResponse]: The response model.
        """

    def suspend_user(
        self,
        user_id: int,
        actor_username: str,
        db: Connection,
        request_id: str,
    ) -> ResponseModel[UserResponse]:
        """
        Suspends a user from the system.
        
        Args:
            user_id (int): The ID of the user.
            actor_username (str): The username of the logged-in user suspending the user.
            db (Connection): The database connection.
            request_id (str): The request ID.
        
        Returns:
            ResponseModel[UserResponse]: The response model.
        """

    def view_single_user(
        self,
        user_id: int,
        db: Connection,
        request_id: str,
    ) -> ResponseModel[UserResponse]:
        """
        Views a single user from the system.
        
        Args:
            user_id (int): The ID of the user.
            db (Connection): The database connection.
            request_id (str): The request ID.
        
        Returns:
            ResponseModel[UserResponse]: The response model.
        """

    def view_all_users(
        self,
        filter_by: Optional[dict],
        db: Connection,
        request_id: str,
        skip: int = 0,
        limit: int = 15,
    ) -> ResponseModel[list[UserResponse]]:
        """
        Views all users from the system.
        
        Args:
            filter_by (Optional[dict]): The filter to apply.
            db (Connection): The database connection.
            request_id (str): The request ID.
            skip (int): The number of users to skip.
            limit (int): The number of users to return.
        
        Returns:
            ResponseModel[list[UserResponse]]: The response model.
        """
