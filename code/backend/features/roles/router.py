"""
/features/roles/router.py

Implements the routers for the roles feature
"""

# Importing the necessary modules 
from fastapi import APIRouter, Query, Request, status
from typing import Annotated, List

# Importing from local modules 
from core.logging import Logger
from core.requesthelper import RequestIDGenerator
from core.response_model import ResponseModel
from database.researchinfo.connection import RelationalDatabaseConnection
from features.roles.interfaces import RolesInterface
from features.roles.services import RolesService
from features.roles.schema.input import RolesInput
from features.roles.schema.response import RolesResponse, RoleWithPermissionsResponse

# Creating a router
roles_router = APIRouter(prefix = "/roles", tags = ["Roles"])

# Creating a logger for the application 
roles_logger = Logger("roles_logger").initialize_logger()


# Setting a roles service instance 
roles_service: RolesInterface = RolesService()
assert isinstance(roles_service, RolesInterface)

# Storing the database connection and request ID dependency
db_conn = RelationalDatabaseConnection().db_connection
req_id = RequestIDGenerator().request_id

@roles_router.post(
    path = "/add", 
    status_code = status.HTTP_201_CREATED,
    response_model = ResponseModel[RoleWithPermissionsResponse]
)
def add_new_role(
    request: Request,
    role_info: RolesInput,
    db: db_conn,
    request_id: req_id
):
    """
    Endpoint to add a new role
    
    Args:
        role_info (RolesInput): The role information to be added
        db (db_conn): The database connection
        request_id (req_id): The request ID
    
    Returns:
        ResponseModel[RoleWithPermissionsResponse]: The response model containing the added role and its permissions
    """
    return roles_service.add_new_role(role_info, request.state.user_info.username, db, request_id)

@roles_router.get(
    path = "/view/all", 
    status_code = status.HTTP_200_OK,
    response_model = ResponseModel[List[RolesResponse]]
)
def get_all_roles(
    db: db_conn,
    request_id: req_id,
    limit: Annotated[int, Query(ge = 1, le = 100)] = 10,
    skip: Annotated[int, Query(ge = 0)] = 0
):
    """
    Endpoint to get all roles
    
    Args:
        db (db_conn): The database connection
        request_id (req_id): The request ID
    
    Returns:
        ResponseModel[List[RolesResponse]]: The response model containing all roles
    """
    return roles_service.get_all_roles(db, request_id, limit, skip)

@roles_router.get(
    path = "/view/{role_id}",
    status_code = status.HTTP_200_OK,
    response_model = ResponseModel[RoleWithPermissionsResponse]
)
def get_role(
    role_id: int,
    db: db_conn,
    request_id: req_id
):
    """
    Endpoint to get a role and its permissions

    Args:
        role_id (int): The ID of the role
        db (db_conn): The database connection
        request_id (req_id): The request ID

    Returns:
        ResponseModel[RoleWithPermissionsResponse]: The role and its permissions
    """
    return roles_service.get_role(role_id, db, request_id)

@roles_router.delete(
    path = "/delete/{role_id}",
    status_code = status.HTTP_200_OK,
    response_model = ResponseModel[RolesResponse]
)
def delete_role(
    role_id: int,
    db: db_conn,
    request_id: req_id
):
    """
    Endpoint to delete a role
    
    Args:
        role_id (int): The ID of the role to be deleted
        db (db_conn): The database connection
        request_id (req_id): The request ID
    
    Returns:
        ResponseModel[RolesResponse]: The response model containing the deleted role
    """
    return roles_service.delete_role(role_id, db, request_id)