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
from features.roles.schema.input import RolesInput
from features.roles.schema.response import RolesResponse, RoleWithPermissionsResponse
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

    def _role_permissions(self, role_id: int, db: Connection) -> list[PermissionsResponse]:
        rows = self.queryagent.execute_query(
            db_connection = db,
            query = self.roles_query.GET_ROLE_PERMISSIONS,
            params = (role_id,),
            return_single = False
        )
        return [PermissionsResponse(**row) for row in (rows or [])]

    def add_new_role(
        self,
        role_info: RolesInput,
        actor_username: str,
        db: Connection,
        request_id: str
    ):
        self.roles_service_logger.info("Adding a new role [{}]".format(request_id))

        permission_ids = list(dict.fromkeys(role_info.permissions))

        # The role and its permissions are saved together or not at all
        db.begin()
        try:
            self.queryagent.execute_query(
                db_connection = db,
                query = self.roles_query.INSERT_ROLE,
                params = (role_info.role_title, role_info.role_description, role_info.is_critical, actor_username)
            )
            role = self.queryagent.execute_query(
                db_connection = db,
                query = self.roles_query.GET_LAST_INSERTED_ROLE
            )
            self.queryagent.execute_multiple_queries(
                db_connection = db,
                queries = [self.roles_query.INSERT_ROLE_TO_PERM] * len(permission_ids),
                params = [(role["role_id"], permission_id, actor_username) for permission_id in permission_ids]
            )
            db.commit()
        except Exception as e:
            db.rollback()
            if isinstance(e, APIException):
                e.request_id = request_id
            raise

        self.roles_service_logger.info("Role added successfully [{}]".format(request_id))
        return ResponseModel(
            server_status_code = status.HTTP_201_CREATED,
            request_id = request_id,
            api_data = APIResponse(
                api_status_code = 20100,
                api_status_message = "Role created successfully",
                data = RoleWithPermissionsResponse(**role, permissions = self._role_permissions(role["role_id"], db))
            )
        ).to_json_response()

    def _check_next_available_url(
        self,
        db: Connection,
        skip: int,
        limit: int
    ) -> str | None:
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
        roles_query = self.queryagent.execute_query(
            db_connection = db,
            query = self.roles_query.GET_ALL_ROLES,
            params = (limit, skip),
            return_single = False
        ) or []

        self.roles_service_logger.info("Roles retrieved successfully [{}]".format(request_id))
        return ResponseModel(
            server_status_code = status.HTTP_200_OK,
            request_id = request_id,
            api_url = self._check_next_available_url(db, skip, limit),
            api_data = APIResponse(
                api_status_code = 20000,
                api_status_message = "Roles retrieved successfully",
                data = [RolesResponse(**role) for role in roles_query]
            )
        ).to_json_response()

    def get_role(
        self,
        role_id: int,
        db: Connection,
        request_id: str
    ):
        role = self.queryagent.execute_query(
            db_connection = db,
            query = self.roles_query.GET_ROLE_BY_ID,
            params = (role_id,)
        )
        if not role:
            raise APIException(
                request_id = request_id,
                api_status_code = 40400,
                api_status_message = "Role not found"
            )

        return ResponseModel(
            server_status_code = status.HTTP_200_OK,
            request_id = request_id,
            api_data = APIResponse(
                api_status_code = 20000,
                api_status_message = "Role retrieved successfully",
                data = RoleWithPermissionsResponse(**role, permissions = self._role_permissions(role_id, db))
            )
        ).to_json_response()

    def delete_role(
        self,
        role_id: int,
        db: Connection,
        request_id: str
    ):
        role = self.queryagent.execute_query(
            db_connection = db,
            query = self.roles_query.GET_ROLE_BY_ID,
            params = (role_id,),
            return_single = True
        )

        if not role:
            self.roles_service_logger.error("Role not found [{}]".format(request_id))
            raise APIException(
                request_id = request_id,
                api_status_code = 40400,
                api_status_message = "Role not found"
            )

        try:
            self.queryagent.execute_query(
                db_connection = db,
                query = self.roles_query.DELETE_ROLE,
                params = (role_id,)
            )
        except APIException as e:
            # A foreign key is the only way this delete can fail
            if e.api_status_code == 40000:
                e.api_status_message = "Users still have this role. Move them to another role first."
            e.request_id = request_id
            raise

        self.roles_service_logger.info("Role deleted successfully [{}]".format(request_id))
        return ResponseModel(
            server_status_code = status.HTTP_200_OK,
            request_id = request_id,
            api_data = APIResponse(
                api_status_code = 20000,
                api_status_message = "Role deleted successfully",
                data = RolesResponse(**role)
            )
        ).to_json_response()
