"""
features/users/services.py

Business logic for the 'users' feature. Called by the router.
"""

# Importing the necessary modules 
from fastapi import status
from pydantic import SecretStr
from pymysql.connections import Connection
from typing import Optional

# Importing from local modules 
from core.logging import Logger
from core.exceptions import APIException
from core.response_model import ResponseModel, APIResponse
from core.security import PasswordManager
from database.query_executor import QueryExecutor
from features.users.exceptions import (
    UserDeleteError,
    UserNotDefined,
    UserNotFoundError,
    UserUpdateError,
)
from features.users.schema.input import UserDetails
from features.users.schema.response import UserResponse
from features.users.interfaces import UserInterface
from features.users.query import UserQuery

# Creating a logger for the application 
user_logger = Logger("user_logger").initialize_logger()

class UserService(UserInterface):
    """
    Service class for user-related operations.
    """
    queryagent = QueryExecutor()
    user_query = UserQuery()
    user_service_logger = Logger("user_service_logger").initialize_logger()
    password_manager = PasswordManager()

    @property
    def purpose(self) -> str:
        return "Handles user creation, updates, suspension, deletion, and retrieval."
    
    def add_new_user(
        self, 
        user_details: UserDetails, 
        db: Connection, 
        request_id: str
    ) -> ResponseModel[UserResponse]:
        user_logger.info(
            "POST /users/add [{}] - Add new user request received for user: {}".format(request_id, user_details.username)
        )

        try:
            # Hashing the user's password before inserting into the database
            hashed_password = self.password_manager.encrypt_password(
                user_details.password.get_secret_value()
            )

            # Calling the query to insert user information to the database
            self.queryagent.execute_query(
                db_connection = db, 
                query = self.user_query.INSERT_USER, 
                params = (
                    user_details.username,
                    hashed_password, 
                    user_details.email, 
                    user_details.first_name, 
                    user_details.last_name, 
                    user_details.user_type,
                    user_details.is_active,
                    user_details.role_id,
                    user_details.supervisor_id,
                    user_details.created_by
                )
            )

            # Fetching the newly created user record
            query = self.queryagent.execute_query(
                db_connection = db,
                query = self.user_query.VIEW_USER_BY_USERNAME,
                params = (user_details.username,)
            )

            if query: 
                user_logger.info(
                    "POST /users/add [{}] - User added successfully: {}".format(request_id, user_details.username)
                )
                return ResponseModel(
                    server_status_code = status.HTTP_201_CREATED,
                    request_id = request_id,
                    api_data = APIResponse(
                        api_status_code = 20100,
                        api_status_message = "User added successfully", 
                        data = UserResponse(**query)
                    )
                ).to_json_response()

            raise UserNotDefined(request_id = request_id)

        except APIException:
            raise
        except Exception: 
            raise UserNotDefined(request_id = request_id)

    def update_user_password(
        self,
        user_id: int,
        new_password: SecretStr,
        db: Connection,
        request_id: str,
    ):
        user_logger.info(
            "PUT /users/update/password [{}] - Update user password request received for user: {}".format(request_id, user_id)
        )
        
        try:
            # Calling the query to update user password
            self.queryagent.execute_query(
                db_connection = db, 
                query = self.user_query.UPDATE_USER_PASSWORD, 
                params = (
                    self.password_manager.encrypt_password(
                        new_password.get_secret_value()
                    ),
                    user_id
                )
            )

            # Fetching the updated user record
            query = self.queryagent.execute_query(
                db_connection = db,
                query = self.user_query.VIEW_SINGLE_USER,
                params = (user_id,)
            )
            
            if query: 
                user_logger.info(
                    "PUT /users/update/password [{}] - User password updated successfully for user: {}".format(request_id, user_id)
                )
                return ResponseModel(
                    server_status_code = status.HTTP_200_OK,
                    request_id = request_id,
                    api_data = APIResponse(
                        api_status_code = 20000,
                        api_status_message = "User password updated successfully", 
                        data = UserResponse(**query)
                    )
                ).to_json_response()

            raise UserUpdateError(
                "Unable to update user password at this time.",
                request_id = request_id
            )

        except APIException:
            raise
        except Exception: 
            raise UserUpdateError(
                "Unable to update user password at this time.",
                request_id = request_id
            )

    def suspend_user(
        self,
        user_id: int,
        db: Connection,
        request_id: str,
    ): 

        user_logger.info(
            "PUT /users/suspend [{}] - Suspend user request received for user: {}".format(request_id, user_id)
        )
        
        try:
            # Calling the query to suspend user
            self.queryagent.execute_query(
                db_connection = db, 
                query = self.user_query.SUSPEND_USER, 
                params = (user_id,)
            )

            # Fetching the suspended user record
            query = self.queryagent.execute_query(
                db_connection = db,
                query = self.user_query.VIEW_SINGLE_USER,
                params = (user_id,)
            )
            
            if query: 
                user_logger.info(
                    "PUT /users/suspend [{}] - User suspended successfully for user: {}".format(request_id, user_id)
                )
                return ResponseModel(
                    server_status_code = status.HTTP_200_OK,
                    request_id = request_id,
                    api_data = APIResponse(
                        api_status_code = 20000,
                        api_status_message = "User suspended successfully", 
                        data = UserResponse(**query)
                    )
                ).to_json_response()

            raise UserUpdateError(
                "Unable to suspend user at this time.",
                request_id = request_id
            )

        except APIException:
            raise
        except Exception: 
            raise UserUpdateError(
                "Unable to suspend user at this time.",
                request_id = request_id
            )

    def delete_user(
        self,
        user_id: int,
        db: Connection,
        request_id: str,
    ):
        user_logger.info(
            "DELETE /users/remove [{}] - Remove user request received for user: {}".format(request_id, user_id)
        )
        
        try:
            # Fetching the user before deleting so we can return the removed user
            query = self.queryagent.execute_query(
                db_connection = db,
                query = self.user_query.VIEW_SINGLE_USER,
                params = (user_id,)
            )

            if not query:
                raise UserDeleteError(request_id = request_id)

            # Calling the query to delete user
            self.queryagent.execute_query(
                db_connection = db, 
                query = self.user_query.DELETE_USER, 
                params = (user_id,)
            )
            
            user_logger.info(
                "DELETE /users/remove [{}] - User removed successfully for user: {}".format(request_id, user_id)
            )
            return ResponseModel(
                server_status_code = status.HTTP_200_OK,
                request_id = request_id,
                api_data = APIResponse(
                    api_status_code = 20000,
                    api_status_message = "User removed successfully", 
                    data = UserResponse(**query)
                )
            ).to_json_response()

        except APIException:
            raise
        except Exception: 
            raise UserDeleteError(request_id = request_id)


    def view_single_user(
        self,
        user_id: int,
        db: Connection,
        request_id: str,
    ):
        user_logger.info(
            "GET /users/view/{user_id} [{}] - View user request received for user: {}".format(request_id, user_id)
        )
        
        try:
            # Calling the query to view user
            query = self.queryagent.execute_query(
                db_connection = db, 
                query = self.user_query.VIEW_SINGLE_USER, 
                params = (user_id,)
            )
            
            if query: 
                user_logger.info(
                    "GET /users/view/{user_id} [{}] - User viewed successfully for user: {}".format(request_id, user_id)
                )
                return ResponseModel(
                    server_status_code = status.HTTP_200_OK,
                    request_id = request_id,
                    api_data = APIResponse(
                        api_status_code = 20000,
                        api_status_message = "User viewed successfully", 
                        data = UserResponse(**query)
                    )
                ).to_json_response()

            raise UserNotFoundError(request_id = request_id)

        except APIException:
            raise
        except Exception: 
            raise UserNotFoundError(request_id = request_id)

    def _check_next_available_url(
        self, 
        db: Connection, 
        skip: int, 
        limit: int
    ) -> str | None:

        try: 
            query = self.queryagent.execute_query(
                db_connection = db, 
                query = self.user_query.CHECK_NEXT_AVAILABLE_URL
            )
            
            if query: 
                # Checking if there are more rows remaining after the current page
                if query.get("total_users", 0) > skip + limit:
                    return "/users/view/all?skip={}&limit={}".format(skip + limit, limit)
                else:
                    return None

            else: 
                return None
                
        except Exception: 
            return None

    def view_all_users(
        self,
        filter_by: Optional[dict],
        db: Connection,
        request_id: str,
        skip: int = 0,
        limit: int = 15,
    ):
        user_logger.info(
            "GET /users/view/all [{}] - View all users request received".format(request_id)
        )
        
        try:
            # Calling the query to view all users (LIMIT %s OFFSET %s)
            query = self.queryagent.execute_query(
                db_connection = db, 
                query = self.user_query.VIEW_ALL_USERS, 
                params = (limit, skip),
                return_single = False
            )
            
            if query is not None: 
                # Checking if there's a next available URL
                next_available_url = self._check_next_available_url(db, skip, limit)
                
                user_logger.info(
                    "GET /users/view/all [{}] - Users viewed successfully".format(request_id)
                )
                return ResponseModel(
                    server_status_code = status.HTTP_200_OK,
                    request_id = request_id,
                    api_url = next_available_url,
                    api_data = APIResponse(
                        api_status_code = 20000,
                        api_status_message = "Users viewed successfully", 
                        data = [UserResponse(**user) for user in query]
                    )
                ).to_json_response()

        except APIException:
            raise
        except Exception: 
            raise UserNotFoundError(
                "Unable to view users at this time.",
                request_id = request_id
            )