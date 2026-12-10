"""
/features/auth/services.py

Implements the service layer for the auth feature.
"""

# Importing the necessary modules 
from fastapi import status
from pymysql.connections import Connection

# Importing from local modules 
from core.exceptions import APIException
from core.security import PasswordManager, JWTManager
from core.response_model import ResponseModel, APIResponse
from core.logging import Logger
from database.query_executor import QueryExecutor
from features.auth.interfaces import AuthInterface
from features.auth.query import AuthQuery
from features.auth.schema.input import UserInformation
from features.auth.schema.response import CurrentUserResponse, TokenResponse

class AuthService(AuthInterface): 
    queryagent = QueryExecutor()
    auth_query = AuthQuery()
    password_manager = PasswordManager()
    jwt_manager = JWTManager()
    auth_service_logger = Logger("auth_service_logger").initialize_logger()

    @property
    def purpose(self) -> str:
        return "Handles user authentication, token invalidation, and token renewal."

    def successful_login_response(self, query, request_id: str):
        """
        Returns a successful login response with the access token and user information.
        
        Args:
            query (dict): The query result containing user information.
            request_id (str): The request ID of the login request.
        
        Returns:
            ResponseModel: A response model containing the access token and user information.
        """
        self.auth_service_logger.info("Login successful [{}]".format(request_id))

        # Getting the necessary data to generate the access token
        user_data = UserInformation(
            username = query.get("username"),
            user_type = query.get("user_type"),
            role_id = query.get("role_id")
        )

        # Generating the access token
        access_token = self.jwt_manager.encode_jwt_token(user_data)

        # Returning the access token and user information
        return ResponseModel(
            server_status_code = status.HTTP_200_OK,
            request_id = request_id,
            api_data = APIResponse(
                api_status_code = 20000, 
                api_status_message = "Login successful",
                data = access_token
            )
        ).to_json_response()

    def login(
        self,
        username: str, 
        password: str, 
        db: Connection, 
        request_id: str):
        self.auth_service_logger.info("Login request received for user: {} [{}]".format(username,request_id))

        # Calling the query to validate the user credentials 
        query = self.queryagent.execute_query(
            db,
            self.auth_query.VALIDATE_USER,
            (username,)
        )

        # Checking if the user exists and the password is correct
        if query and self.password_manager.verify_password(password, query.get("password")):

            if query.get("is_active") == True:
                return self.successful_login_response(query, request_id)

            else: 
                self.auth_service_logger.warning("User account is inactive [{}]".format(request_id))
                raise APIException(
                    request_id = request_id,
                    api_status_code = 40300,
                    api_status_message = "Forbidden: User account is inactive"
                )
            
        else:
            self.auth_service_logger.warning("Invalid username or password [{}]".format(request_id))
            raise APIException(
                request_id = request_id,
                api_status_code = 40100,
                api_status_message = "Unauthorized: Invalid username or password"
            )
        

    def logout(self, token: str, db: Connection, request_id: str):
        self.auth_service_logger.info("Logout request received [{}]".format(request_id))
        
        # Executing the query to invalidate the token
        self.queryagent.execute_query(
            db,
            self.auth_query.INVALIDATE_TOKEN,
            (token,)
        )

        # Return success 
        return ResponseModel(
            server_status_code = status.HTTP_200_OK,
            request_id = request_id,
            api_data = APIResponse(
                api_status_code = 20000, 
                api_status_message = "Logout successful"
            )
        ).to_json_response()

    def _new_token_issued_response(
        self,
        old_token: str,
        renewed_token: TokenResponse,
        db: Connection,
        request_id: str
    ):
        """
        Helper method to invalidate the old token and issue a new one.
        
        Args:
            old_token (str): The old token to be invalidated.
            renewed_token (TokenResponse): The renewed token response.
            db (Connection): The database connection.
            request_id (str): The request ID of the current request.
        
        Returns:
            ResponseModel: A response model containing the renewed token.
        """
        self.auth_service_logger.info("Invalidating old token and issuing new one. [{}]".format(request_id))
       
        # Executing the query to invalidate the old token
        self.queryagent.execute_query(
            db,
            self.auth_query.INVALIDATE_TOKEN,
            (old_token,)
        )

        # Returning the newly issued token response
        return ResponseModel(
            server_status_code = status.HTTP_200_OK,
            request_id = request_id,
            api_data = APIResponse(
                api_status_code = 20000,
                api_status_message = "Token expired. New token issued successfully",
                data = renewed_token
            )
        ).to_json_response()

    def _valid_token_retained_response(
        self,
        retained_token: TokenResponse,
        request_id: str
    ):
        """
        Helper method to retain the existing valid token.
        
        Args:
            retained_token (TokenResponse): The retained token response.
            request_id (str): The request ID of the current request.
        
        Returns:
            ResponseModel: A response model containing the retained token.
        """
        self.auth_service_logger.info("Token is still valid. Retaining the same token. [{}]".format(request_id))
       
        # Returning the existing valid token response
        return ResponseModel(
            server_status_code = status.HTTP_200_OK,
            request_id = request_id,
            api_data = APIResponse(
                api_status_code = 20000,
                api_status_message = "Token is still valid",
                data = retained_token
            )
        ).to_json_response()

    def refresh(self, token: str, db: Connection, request_id: str):
        self.auth_service_logger.info("Refreshing token. [{}]".format(request_id))
        
        # Renewing the token
        renewed_token = self.jwt_manager.renew_jwt_token(token, db, request_id)

        # Checking if a new token was issued or the old token still has time left
        if renewed_token.access_token != token:
            return self._new_token_issued_response(token, renewed_token, db, request_id)
        else:
            return self._valid_token_retained_response(renewed_token, request_id)

    def current_user(self, user_info: UserInformation, db: Connection, request_id: str):
        role = self.queryagent.execute_query(db, self.auth_query.GET_ROLE_TITLE, (user_info.role_id,))
        rows = self.queryagent.execute_query(
            db, self.auth_query.GET_ROLE_PERMISSION_NAMES, (user_info.role_id,), return_single = False
        )
        return ResponseModel(
            server_status_code = status.HTTP_200_OK,
            request_id = request_id,
            api_data = APIResponse(
                api_status_code = 20000,
                api_status_message = "Current user retrieved successfully",
                data = CurrentUserResponse(
                    username = user_info.username,
                    user_type = user_info.user_type,
                    role_id = user_info.role_id,
                    role_title = role["role_title"] if role else None,
                    permissions = [row["permission_name"] for row in (rows or [])]
                )
            )
        ).to_json_response()

    def is_user_active(self, username: str, db: Connection) -> bool:
        query = self.queryagent.execute_query(db, self.auth_query.CHECK_ACTIVE, (username,))
        return bool(query and query.get("is_active"))

    def check_invalid_token(self, token: str, db: Connection):
        """
        Check if the token has been invalidated.
        
        Args:
            token (str): The token to be checked.
            db (Connection): The database connection.
        
        Returns:
            bool: True if the token has been invalidated, False otherwise.
        """
        self.auth_service_logger.info("Checking if the token has been invalidated.")

        # Passing the query and the input data 
        query = self.queryagent.execute_query(
            db,
            self.auth_query.CHECK_INVALID,
            (token,)
        )

        # Checking if the token is present in the invalidated tokens table
        if query and query.get("is_present"):
            return True
        else:
            return False

    def check_access_permission(
        self,
        role_id: int, 
        permission_id: int, 
        request_id: str,
        db: Connection):
        """
        Check if the role has the permission.
        
        Args:
            role_id (int): The role ID to be checked.
            permission_id (int): The permission ID to be checked.
            request_id (str): The request ID of the current request.
            db (Connection): The database connection.
        
        Returns:
            bool: True if the role has the permission, False otherwise.
        """
        self.auth_service_logger.info(
            "Checking if the role {} has the permission {}. [{}]"
            .format(role_id, permission_id, request_id)
        )

        # Passing the query and the input data 
        query = self.queryagent.execute_query(
            db,
            self.auth_query.CHECK_ROLE_PERMISSION,
            (role_id, permission_id)
        )

        # Checking if the role has the permission
        if query and query.get("is_present"):
            return True
        else:
            return False

