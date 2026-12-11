"""
/features/router.py

This file applies all the feature routers to the main app.
"""

# Importing the necessary modules 
from fastapi import APIRouter, Depends, Request
from typing import Annotated

# Importing from local modules
from core.exceptions import APIException
from core.requesthelper import RequestIDGenerator 
from core.security import JWTManager
from database.researchinfo.connection import RelationalDatabaseConnection
from features.auth.schema.input import UserInformation
from features.auth.services import AuthService
from features.permission_manager import PERMISSION_MAPPER
from features.users.router import user_router
from features.permissions.router import permissions_router
from features.roles.router import roles_router
from features.audit.router import audit_router
from features.research.router import research_router
from features.research.deliverables.router import deliverables_router
from features.research.literatures.router import literatures_router
from features.research.experiments.router import experiment_router

# Creating instances of the managers and dependencies
jwt_manager = JWTManager()
auth_service = AuthService()
db_conn = RelationalDatabaseConnection().db_connection
req_id = RequestIDGenerator().request_id


def validate_user_access(
    request: Request,
    user_info: Annotated[UserInformation, Depends(jwt_manager.decode_jwt_token)],
    db: db_conn,
    request_id: req_id
):
    # Get the method and the route template
    method = request.method
    route_template = request.scope["route"].path
    
    # Getting the permission associated with the route and method
    permission = PERMISSION_MAPPER.get(method, {}).get(route_template, None)
    
    if not permission:
        raise APIException(
            api_status_code = 40300,
            api_status_message = "Permission not found",
            request_id = request_id
        )
    
    # Check if the user has the permission
    if not auth_service.check_access_permission(user_info.role_id, permission, request_id, db):
        raise APIException(
            api_status_code = 40301,
            api_status_message = "Permission denied",
            request_id = request_id
        )
    
    request.state.user_info = user_info

# Creating a router for the features
router = APIRouter(dependencies=[Depends(validate_user_access)])

# Including the feature routers -- Adding a new feature? Add the router here
router.include_router(audit_router)
router.include_router(user_router)
router.include_router(permissions_router)
router.include_router(roles_router)
router.include_router(research_router)
router.include_router(deliverables_router)
router.include_router(literatures_router)
router.include_router(experiment_router)


