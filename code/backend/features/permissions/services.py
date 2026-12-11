"""
/features/permissions/services.py

Implements the business logic for the permissions feature
"""

# Importing the necessary modules 
from fastapi import status
from pymysql.connections import Connection
from typing import List

# Importing from local modules
from core.logging import Logger
from core.response_model import ResponseModel, APIResponse
from database.query_executor import QueryExecutor
from features.permissions.interfaces import PermissionsInterface
from features.permissions.schema.response import PermissionsResponse
from features.permissions.exceptions import PermissionNotFound
from features.permissions.query import PermissionsQuery

class PermissionsService(PermissionsInterface):
    """
    Service class for the permissions feature
    """
    queryagent = QueryExecutor()
    permissions_query = PermissionsQuery()
    permissions_service_logger = Logger("permissions_service_logger").initialize_logger()

    @property
    def purpose(self) -> str:
        return "This service implements the business logic for the permissions feature"

    def _check_available_url(self, limit: int, skip: int, db: Connection) -> str | None:
        query = self.queryagent.execute_query(
            db_connection = db,
            query = self.permissions_query.CHECK_AVAILABLE_PERMISSIONS
        )
        if query and query["total_permissions"] > limit + skip:
            return "/permissions/view/all?limit={}&skip={}".format(limit, skip + limit)
        return None
    
    def view_permissions(
        self, 
        db: Connection, 
        request_id: str, 
        limit: int, 
        skip: int
    ) -> ResponseModel[List[PermissionsResponse]]:
        query = self.queryagent.execute_query(
            db_connection = db,
            query = self.permissions_query.VIEW_ALL_PERMISSIONS,
            params = (limit, skip),
            return_single = False
        ) or []

        if not query:
            raise PermissionNotFound(request_id = request_id)

        self.permissions_service_logger.info("Permissions retrieved successfully [{}]".format(request_id))
        return ResponseModel(
            server_status_code = status.HTTP_200_OK,
            request_id = request_id,
            api_url = self._check_available_url(limit, skip, db),
            api_data = APIResponse(
                api_status_code = 20000,
                api_status_message = "Permissions retrieved successfully",
                data = [PermissionsResponse(**permission) for permission in query]
            )
        ).to_json_response()
