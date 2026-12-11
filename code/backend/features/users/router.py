"""
features/users/router.py

Router that implements the application's user management.
"""

# Importing the necessary modules 
from fastapi import APIRouter, Body, Request, status
from pydantic import SecretStr
from typing import Annotated, List

# Importing from local modules 
from core.logging import Logger
from core.requesthelper import RequestIDGenerator
from core.response_model import ResponseModel
from database.researchinfo.connection import RelationalDatabaseConnection
from features.users.interfaces import UserInterface
from features.users.services import UserService 
from features.users.schema.input import UserDetails
from features.users.schema.response import UserResponse

# Creating a router
user_router = APIRouter(prefix = "/users", tags = ["Users"])

# Creating a logger for the application 
user_logger = Logger("user_logger").initialize_logger()

# Setting a user service instance 
user_service: UserInterface = UserService()
assert isinstance(user_service, UserInterface)

# Storing the database connection and request ID dependency
db_conn = RelationalDatabaseConnection().db_connection
req_id = RequestIDGenerator().request_id

@user_router.post(
    path = "/add",
    status_code = status.HTTP_201_CREATED, 
    response_model = ResponseModel[UserResponse]
)
def add_new_user(
    user_details: UserDetails, 
    request: Request,
    db: db_conn, 
    request_id: req_id
): 
    """
    Endpoint to add a new user to the system.
    
    Args:
        user_details (UserDetails): The user details to add.
        db (db_conn): The database connection.
        request_id (req_id): The request ID for logging.
    
    Returns:
        ResponseModel[UserResponse]: The response model containing the added user.
    """

    # Calling the service layer to add the user
    return user_service.add_new_user(user_details, request.state.user_info.username, db, request_id)

# TODO {@stridefox}: Implement multiple user onboarding with excel 

@user_router.put(
    path = "/update/password", 
    status_code = status.HTTP_200_OK, 
    response_model = ResponseModel[UserResponse]
)
def update_user_password(
    user_id: Annotated[int, Body()],
    new_password: Annotated[SecretStr, Body()],
    request: Request,
    db: db_conn,
    request_id: req_id,
):
    """
    Endpoint to update a user's password.
    
    Args:
        user_id (int): The ID of the user whose password needs to be updated.
        new_password (SecretStr): The new password for the user.
        db (db_conn): The database connection.
        request_id (req_id): The request ID for logging.
    
    Returns:
        ResponseModel[UserResponse]: The response model containing the updated user.
    """

    # Calling the service layer to update the password
    return user_service.update_user_password(user_id, new_password, request.state.user_info.username, db, request_id)

@user_router.put(
    path = "/suspend",
    status_code = status.HTTP_200_OK,
    response_model = ResponseModel[UserResponse]
)
def suspend_user(
    user_id: int,
    request: Request,
    db: db_conn,
    request_id: req_id,
):
    """
    Endpoint to suspend a user from the system.
    
    Args:
        user_id (int): The ID of the user to suspend.
        db (db_conn): The database connection.
        request_id (req_id): The request ID for logging.
    
    Returns:
        ResponseModel[UserResponse]: The response model containing the suspended user.
    """
    
    # Calling the service layer to suspend the user
    return user_service.suspend_user(user_id, request.state.user_info.username, db, request_id)


@user_router.delete(
    path = "/remove",
    status_code = status.HTTP_200_OK,
    response_model = ResponseModel[UserResponse]
)
def delete_user(
    user_id: int,
    db: db_conn,
    request_id: req_id,
):
    """
    Endpoint to remove a user from the system.
    
    Args:
        user_id (int): The ID of the user to remove.
        db (db_conn): The database connection.
        request_id (req_id): The request ID for logging.
    
    Returns:
        ResponseModel[UserResponse]: The response model containing the removed user.
    """
    
    # Calling the service layer to delete the user
    return user_service.delete_user(user_id, db, request_id)

@user_router.get(
    path = "/view/all",
    status_code = status.HTTP_200_OK,
    response_model = ResponseModel[List[UserResponse]]
)
def view_all_users(
    db: db_conn,
    request_id: req_id,
    skip: int = 0,
    limit: int = 15,
):
    """
    Endpoint to view all users from the system.
    
    Args:
        db (db_conn): The database connection.
        request_id (req_id): The request ID for logging.
        skip (int): The number of records to skip.
        limit (int): The number of records to return.
    
    Returns:
        ResponseModel[List[UserResponse]]: The response model containing the user details.
    """
    
    # Calling the service layer to view all users
    return user_service.view_all_users(None, db, request_id, skip, limit)

@user_router.get(
    path = "/view/{user_id}",
    status_code = status.HTTP_200_OK,
    response_model = ResponseModel[UserResponse]
)
def view_single_user(
    user_id: int,
    db: db_conn,
    request_id: req_id,
):
    """
    Endpoint to view a single user from the system.
    
    Args:
        user_id (int): The ID of the user to view.
        db (db_conn): The database connection.
        request_id (req_id): The request ID for logging.
    
    Returns:
        ResponseModel[UserResponse]: The response model containing the user details.
    """
    
    # Calling the service layer to view the user
    return user_service.view_single_user(user_id, db, request_id)