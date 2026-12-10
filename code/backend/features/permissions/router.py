"""
features/permissions/router.py

Implements the router for the permissions feature.
"""

# Importing the necessary modules 
from fastapi import APIRouter, Query, status
from typing import Annotated, List

# Importing from local modules 
from core.logging import Logger
from core.requesthelper import RequestIDGenerator
from core.response_model import ResponseModel
from database.researchinfo.connection import RelationalDatabaseConnection
from features.permissions.interfaces import PermissionsInterface
from features.permissions.services import PermissionsService
from features.permissions.schema.input import PermissionsInput
from features.permissions.schema.response import PermissionsResponse

# Creating a router
permissions_router = APIRouter(prefix = "/permissions", tags = ["Permissions"])

# Creating a logger for the application 
permissions_logger = Logger("permissions_logger").initialize_logger()


# Setting a permissions service instance 
permissions_service: PermissionsInterface = PermissionsService()
assert isinstance(permissions_service, PermissionsInterface)

# Storing the database connection and request ID dependency
db_conn = RelationalDatabaseConnection().db_connection
req_id = RequestIDGenerator().request_id

@permissions_router.get(
    path = "/view/all", 
    status_code = status.HTTP_200_OK, 
    response_model = ResponseModel[List[PermissionsResponse]]
)
def view_permissions(
    db: db_conn,
    request_id: req_id, 
    limit: Annotated[int, Query(ge = 1, le = 100)] = 10,
    skip: Annotated[int, Query(ge = 0)] = 0
):
    return permissions_service.view_permissions(db, request_id, limit, skip)
