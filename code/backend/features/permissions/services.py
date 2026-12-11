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
from core.response_model import ResponseModel
from database.query_executor import QueryExecutor
from features.permissions.interfaces import PermissionsInterface
from features.permissions.schema.response import PermissionsResponse
from features.permissions.query import PermissionsQuery
from features.permissions.exceptions import PermissionNotFound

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

    def _check_available_url(self, limit: int, skip: int, db: Connection) -> str:

        # Getting the available permissions 
        query = self.queryagent.execute_query(
            db=db,
            query=self.permissions_query.CHECK_AVAILABLE_PERMISSIONS,
            params=None,
            return_single=True
        )
        
        # Checking if the query was successful 
        if query:
            
            if query[0] > limit + skip:
                return "/permissions/view/all?limit={}&skip={}".format(limit, skip + limit)
            else: 
                return None
        else:
            # Returning an error 
            return None
    
    def view_permissions(
        self, 
        db: Connection, 
        request_id: str, 
        limit: int, 
        skip: int
    ) -> ResponseModel[List[PermissionsResponse]]:
        
        # Querying to get the permissions 
        query = self.queryagent.execute_query(
            db=db,
            query=self.permissions_query.VIEW_ALL_PERMISSIONS,
            params=(limit, skip),
            return_single = False
        )

        if query: 
            # Checking for further data 
            available_url = self._check_available_url(limit, skip, db)
            return ResponseModel(
                status=status.HTTP_200_OK,
                message="Permissions retrieved successfully",
                data=query,
                request_id=request_id,
                available_url=available_url
            ).to_json_response()
        else:
            raise PermissionNotFound()
        