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
from core.exceptions import APIException
from core.logging import Logger
from core.response_model import ResponseModel, APIResponse
from core.security import PasswordManager
from database.query_executor import DUPLICATE_ENTRY, MISSING_REFERENCE, ROW_REFERENCED, QueryExecutor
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

    def _actor_id(self, actor_username: str, db: Connection, request_id: str) -> int:
        actor = self.queryagent.execute_query(
            db_connection = db,
            query = self.user_query.VIEW_USER_BY_USERNAME,
            params = (actor_username,)
        )
        if not actor:
            raise UserNotFoundError("The logged-in user no longer exists.", request_id = request_id)
        return actor["user_id"]

    def add_new_user(
        self,
        user_details: UserDetails,
        actor_username: str,
        db: Connection,
        request_id: str
    ) -> ResponseModel[UserResponse]:
        user_logger.info(
            "POST /users/add [{}] - Add new user request received for user: {}".format(request_id, user_details.username)
        )

        # Hashing the user's password before inserting into the database
        hashed_password = self.password_manager.encrypt_password(
            user_details.password.get_secret_value()
        )

        actor_id = self._actor_id(actor_username, db, request_id)

        # Calling the query to insert user information to the database
        try:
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
                    actor_id
                )
            )
        except APIException as error:
            if error.api_status_code == DUPLICATE_ENTRY:
                error.api_status_message = "A user with this username or email already exists."
            elif error.api_status_code == MISSING_REFERENCE:
                error.api_status_message = "The role or supervisor doesn't exist."
            error.request_id = request_id
            raise

        # Fetching the newly created user record (by ID, since the insert trigger trims the username)
        query = self.queryagent.execute_query(
            db_connection = db,
            query = self.user_query.VIEW_LAST_INSERTED_USER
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
        else:
            raise UserNotDefined(request_id = request_id)

    def update_user_password(
        self,
        user_id: int,
        new_password: SecretStr,
        actor_username: str,
        db: Connection,
        request_id: str,
    ):
        user_logger.info(
            "PUT /users/update/password [{}] - Update user password request received for user: {}".format(request_id, user_id)
        )
        
        # Calling the query to update user password
        self.queryagent.execute_query(
            db_connection = db, 
            query = self.user_query.UPDATE_USER_PASSWORD, 
            params = (
                self.password_manager.encrypt_password(
                    new_password.get_secret_value()
                ),
                self._actor_id(actor_username, db, request_id),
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
        else:
            raise UserUpdateError(
                "Unable to update user password at this time.",
                request_id = request_id
            )

    def suspend_user(
        self,
        user_id: int,
        actor_username: str,
        db: Connection,
        request_id: str,
    ):
        user_logger.info(
            "PUT /users/suspend [{}] - Suspend user request received for user: {}".format(request_id, user_id)
        )
        
        # Calling the query to suspend user
        self.queryagent.execute_query(
            db_connection = db, 
            query = self.user_query.SUSPEND_USER,
            params = (self._actor_id(actor_username, db, request_id), user_id)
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
        else:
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
        
        # Fetching the user before deleting so we can return the removed user
        query = self.queryagent.execute_query(
            db_connection = db,
            query = self.user_query.VIEW_SINGLE_USER,
            params = (user_id,)
        )

        if not query:
            raise UserDeleteError(request_id = request_id)

        # Calling the query to delete user
        try:
            self.queryagent.execute_query(
                db_connection = db, 
                query = self.user_query.DELETE_USER, 
                params = (user_id,)
            )
        except APIException as error:
            if error.api_status_code == ROW_REFERENCED:
                error.api_status_message = (
                    "This user is referenced by other records, such as ones they created or logged. "
                    "Suspend them instead."
                )
            error.request_id = request_id
            raise
        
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

    def view_single_user(
        self,
        user_id: int,
        db: Connection,
        request_id: str,
    ):
        user_logger.info(
            "GET /users/view/{{user_id}} [{}] - View user request received for user: {}".format(request_id, user_id)
        )
        
        # Calling the query to view user
        query = self.queryagent.execute_query(
            db_connection = db, 
            query = self.user_query.VIEW_SINGLE_USER, 
            params = (user_id,)
        )
        
        if query: 
            user_logger.info(
                "GET /users/view/{{user_id}} [{}] - User viewed successfully for user: {}".format(request_id, user_id)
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
        else:
            raise UserNotFoundError(request_id = request_id)

    def _check_next_available_url(
        self, 
        db: Connection, 
        skip: int, 
        limit: int
    ) -> str | None:
        query = self.queryagent.execute_query(
            db_connection = db, 
            query = self.user_query.CHECK_NEXT_AVAILABLE_URL
        )
        
        if query and query.get("total_users", 0) > skip + limit:
            return "/users/view/all?skip={}&limit={}".format(skip + limit, limit)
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
        else:
            raise UserNotFoundError(
                "Unable to view users at this time.",
                request_id = request_id
            )