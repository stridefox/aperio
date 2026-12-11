"""
/features/auth/router.py

Router that implements the application's authentication. 
"""

# Importing the necessary modules 
from fastapi import APIRouter, Depends, status
from fastapi.security import OAuth2PasswordRequestForm
from typing import Annotated

# Importing from local modules 
from core.logging import Logger
from core.requesthelper import RequestIDGenerator
from core.response_model import ResponseModel
from core.security import JWTManager
from database.researchinfo.connection import RelationalDatabaseConnection
from features.auth.interfaces import AuthInterface
from features.auth.services import AuthService
from features.auth.schema.input import UserInformation
from features.auth.schema.response import CurrentUserResponse, TokenResponse

# Creating a router
auth_router = APIRouter(prefix = "/auth", tags = ["Authentication"])

# Creating a logger for the application 
auth_logger = Logger("auth_logger").initialize_logger()

# Getting the JWT Manager instance 
jwt_manager = JWTManager()

# Setting an auth service instance 
auth_service: AuthInterface = AuthService()
assert isinstance(auth_service, AuthInterface)

# Storing the database connection and request ID dependency
db_conn = RelationalDatabaseConnection().db_connection
req_id = RequestIDGenerator().request_id

@auth_router.post(
    path = "/login", 
    status_code = status.HTTP_200_OK, 
    response_model = ResponseModel[TokenResponse]
)
def login(
    credentials: Annotated[OAuth2PasswordRequestForm, Depends()],
    db: db_conn,
    request_id: req_id,
):
    """
    Login endpoint for user authentication.
    
    Args:
        credentials (OAuth2PasswordRequestForm): The user's login credentials.
        db (db_conn): The database connection.
        request_id (req_id): The request ID for logging.
    
    Returns:
        ResponseModel[TokenResponse]: The response model containing the access token.
    """
    auth_logger.info(
        "POST /auth/login [{}] - Login request received for user: {}".format(request_id, credentials.username)
    )

    # Calling the service layer to validate the credentials 
    # and return the appropriate outcome
    return auth_service.login(credentials.username, credentials.password, db, request_id)

@auth_router.post(
    path = "/logout", 
    status_code = status.HTTP_200_OK, 
    response_model = ResponseModel
)
def logout(
    raw_token: Annotated[str, Depends(jwt_manager.oauth2_scheme)],
    user: Annotated[UserInformation, Depends(jwt_manager.decode_jwt_token)],
    db: db_conn,
    request_id: req_id,
):
    """
    Logout endpoint for user authentication.
    
    Args:
        raw_token (str): The raw token to invalidate.
        user (UserInformation): The user information.
        db (db_conn): The database connection.
        request_id (req_id): The request ID for logging.
    
    Returns:
        ResponseModel: The response model containing the logout status.
    """
    auth_logger.info(
        "POST /auth/logout [{}] - Logout request received".format(request_id)
    )
    
    # Calling the service layer to invalidate the token
    return auth_service.logout(raw_token, db, request_id)

@auth_router.post(
    path = "/refresh", 
    status_code = status.HTTP_200_OK, 
    response_model = ResponseModel[TokenResponse]
)
def refresh(
    token: Annotated[str, Depends(jwt_manager.oauth2_scheme)],
    db: db_conn,
    request_id: req_id,
):
    """
    Refresh endpoint for user authentication.
    
    Args:
        token (str): The refresh token.
        db (db_conn): The database connection.
        request_id (req_id): The request ID for logging.
    
    Returns:
        ResponseModel[TokenResponse]: The response model containing the refreshed access token.
    """
    auth_logger.info(
        "POST /auth/refresh [{}] - Token refresh request received".format(request_id)
    )

    # Calling the service layer to refresh the token
    return auth_service.refresh(token, db, request_id)

@auth_router.get(
    path = "/me",
    status_code = status.HTTP_200_OK,
    response_model = ResponseModel[CurrentUserResponse]
)
def current_user(
    user_info: Annotated[UserInformation, Depends(jwt_manager.decode_jwt_token)],
    db: db_conn,
    request_id: req_id,
):
    """
    Returns the logged-in user's role and permissions, so the frontend can show the pages they can use.

    Args:
        user_info (UserInformation): The decoded token of the user.
        db (db_conn): The database connection.
        request_id (req_id): The request ID for logging.

    Returns:
        ResponseModel[CurrentUserResponse]: The user's role and permission names.
    """
    return auth_service.current_user(user_info, db, request_id)
