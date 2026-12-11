"""
/features/roles/services.py

Implements the services for the roles feature
"""

# Importing the necessary modules 
from fastapi import status
from pymysql.connections import Connection

# Importing from local modules
from core.exceptions import APIException
from core.logging import Logger
from core.response_model import ResponseModel, APIResponse
from database.query_executor import QueryExecutor
from features.auth.schema.input import UserInformation
from features.roles.schema.input import RolesInput
from features.roles.schema.response import RolesResponse
from features.roles.query import RolesQuery
from features.permissions.schema.response import PermissionsResponse

class RolesService:
    """
    Service class for the roles feature
    """
    queryagent = QueryExecutor()
    roles_query = RolesQuery()
    roles_service_logger = Logger("roles_service_logger").initialize_logger()

    @property
    def purpose(self) -> str:
        return "This service implements the business logic for the roles feature"

    def _assign_role_permissions(
        self,
        role_query: dict,
        permissions_list: list[int],
        user_info: UserInformation,
        db: Connection,
        request_id: str,
    ):
        """
        Helper method to map permissions to a newly created role, retrieve the
        associated permissions, and return the formatted ResponseModel.
        """
        role_id = role_query.get("role_id")
        role_title = role_query.get("role_title")

        # Preparing the queries and parameter tuples for the role-to-permission mappings
        queries = [self.roles_query.INSERT_ROLE_TO_PERM] * len(permissions_list)
        params = [(role_id, permission, user_info.user_id) for permission in permissions_list]

        # Executing the role-to-permission mapping inserts
        self.queryagent.execute_multiple_queries(
            db_connection = db,
            queries = queries,
            params = params
        )

        self.roles_service_logger.info(
            "Role to permission mapping created for role: {} [{}]".format(role_title, request_id)
        )

        # Querying to get the permissions associated with the role
        permissions_query = self.queryagent.execute_query(
            db_connection = db,
            query = self.roles_query.GET_ROLE_PERMISSIONS,
            params = (role_title,),
            return_single = False
        )

        # Serializing the data
        permissions = [PermissionsResponse(**permission) for permission in (permissions_query or [])]
        role = RolesResponse(**role_query)
        role_to_permissions = {
            "role": role,
            "permissions": permissions
        }

        # Returning the result
        return ResponseModel(
            server_status_code = status.HTTP_201_CREATED,
            request_id = request_id,
            api_data = APIResponse(
                api_status_code = 20100,
                api_status_message = "Role created successfully",
                data = role_to_permissions
            )
        ).to_json_response()

    def add_new_role(
        self, 
        role_info: RolesInput,
        user_info: UserInformation,
        db: Connection,
        request_id: str
    ):
        self.roles_service_logger.info("Adding a new role [{}]".format(request_id))
        
        # Executing the query to insert the role
        self.queryagent.execute_query(
            db_connection = db, 
            query = self.roles_query.INSERT_ROLE, 
            params = (role_info.role_title, role_info.role_description, role_info.is_critical, user_info.user_id)
        ) 

        # Getting the inserted role data 
        role_query = self.queryagent.execute_query(
            db_connection = db, 
            query = self.roles_query.GET_ROLE_BY_TITLE, 
            params = (role_info.role_title,)
        )

        if role_query: 
            self.roles_service_logger.info("Role added successfully [{}]".format(request_id))
            return self._assign_role_permissions(
                role_query = role_query,
                permissions_list = role_info.permissions,
                user_info = user_info,
                db = db,
                request_id = request_id
            )
        else:
            self.roles_service_logger.error("Failed to create role [{}]".format(request_id))
            raise APIException(
                request_id = request_id,
                api_status_code = 40000,
                api_status_message = "Unable to create role at this time."
            )

            

    def _check_next_available_url(
        self,
        db: Connection,
        skip: int,
        limit: int
    ) -> str | None:
        """
        Helper method to check if there are more roles remaining after the
        current page and return the next page URL if so.
        """
        query = self.queryagent.execute_query(
            db_connection = db,
            query = self.roles_query.GET_ROLE_COUNT
        )

        if query and query.get("total_roles", 0) > skip + limit:
            return "/roles/view/all?skip={}&limit={}".format(skip + limit, limit)
        return None

    def get_all_roles(
        self, 
        db: Connection, 
        request_id: str,
        limit: int = 10,
        skip: int = 0
    ):
        
        # Querying to get the roles information
        roles_query = self.queryagent.execute_query(
            db_connection = db, 
            query = self.roles_query.GET_ALL_ROLES, 
            params = (limit, skip),
            return_single = False
        )
        
        if roles_query: 
            next_available_url = self._check_next_available_url(db, skip, limit)
            self.roles_service_logger.info("Roles retrieved successfully [{}]".format(request_id))
            
            return ResponseModel(
                server_status_code = status.HTTP_200_OK,
                request_id = request_id,
                api_url = next_available_url,
                api_data = APIResponse(
                    api_status_code = 20000,
                    api_status_message = "Roles retrieved successfully",
                    data = [RolesResponse(**role) for role in roles_query]
                )
            ).to_json_response()

        else:
            self.roles_service_logger.error("Failed to retrieve roles [{}]".format(request_id))
            raise APIException(
                request_id = request_id,
                api_status_code = 40400,
                api_status_message = "No roles found"
            )

    def delete_role(
        self, 
        role_id: int, 
        db: Connection, 
        request_id: str
    ):
        
        # Querying to get information for that role 
        query = self.queryagent.execute_query(
            db_connection = db,
            query = self.roles_query.GET_ROLE_BY_ID,
            params = (role_id,),
            return_single = True
        )

        if query: 

            # Query to delete that role 
            delete_query = self.queryagent.execute_query(
                db_connection = db,
                query = self.roles_query.DELETE_ROLE,
                params = (role_id,)
            )
            
            if delete_query:
                self.roles_service_logger.info("Role deleted successfully [{}]".format(request_id))
                return ResponseModel(
                    server_status_code = status.HTTP_200_OK,
                    request_id = request_id,
                    api_data = APIResponse(
                        api_status_code = 20000,
                        api_status_message = "Role deleted successfully"
                    )
                ).to_json_response()
            else:
                self.roles_service_logger.error("Failed to delete role [{}]".format(request_id))
                raise APIException(
                    request_id = request_id,
                    api_status_code = 50000,
                    api_status_message = "Failed to delete role"
                )
        else:
            self.roles_service_logger.error("Role not found [{}]".format(request_id))
            raise APIException(
                request_id = request_id,
                api_status_code = 40400,
                api_status_message = "Role not found"
            )



