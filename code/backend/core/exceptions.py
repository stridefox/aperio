"""
/core/exceptions.py

This module defines the base exception for the APIs. Features subclass
APIException to declare their own errors, and the handler registered in
main.py turns any of them into a ResponseModel JSON response.
"""

# Importing the necessary modules
from typing import Any

class APIException(Exception):
    """
    Base exception for all API errors in the application.

    Subclasses set their own api_status_code and api_status_message as class
    attributes. Because the handler is registered for APIException, it also
    handles every subclass.

    Attributes:
        api_status_code (int): The status code of the API response. Its
            leading three digits are the HTTP status code (e.g. 40401 -> 404).
            Defaults to 50000.
        api_status_message (str): The error message of the API response.
            Defaults to "Internal server error".
        data (Any): Optional extra details about the error, returned in the
            response's data field.

    Example:
        class UserNotFound(APIException):
            api_status_code = 40401
            api_status_message = "User not found"

        raise UserNotFound(data={"user_id": 7})
    """

    # Defaults used when a subclass doesn't set its own code / message.
    api_status_code: int = 50000
    api_status_message: str = "Internal server error"

    def __init__(
        self,
        message: str | None = None,
        data: Any = None,
        request_id: str | None = None,
        api_status_code: int | None = None,
        api_status_message: str | None = None,
    ):
        """
        Initializes the exception.

        Args:
            message (str | None): The error message. If not given, the class's
                api_status_message is used.
            data (Any): Optional extra details about the error. Defaults to None.
            request_id (str | None): The request ID associated with the failed call.
            api_status_code (int | None): Optional override for the status code.
            api_status_message (str | None): Optional override for the status message.
        """
        if api_status_code is not None:
            self.api_status_code = api_status_code
        self.api_status_message = api_status_message or message or self.api_status_message
        self.data = data
        self.request_id = request_id
        super().__init__(self.api_status_message)

    @property
    def server_status_code(self) -> int:
        """
        Returns the HTTP status code of the response.

        Returns:
            int: The api_status_code without its last two digits
                (e.g. 40401 -> 404).
        """
        return self.api_status_code // 100


class NotAuthenticated(APIException):
    """
    Raised when a request to a protected endpoint does not include
    authentication credentials.
    """
    api_status_code = 40100
    api_status_message = "Not authenticated"


class InvalidToken(APIException):
    """
    Raised when an access token is missing a valid signature, is malformed,
    or is otherwise rejected by core/security.py.
    """
    api_status_code = 40101
    api_status_message = "Invalid authentication token"


class TokenExpired(APIException):
    """
    Raised when an access token's expiry time has passed. The client should
    log in again to get a new token.
    """
    api_status_code = 40102
    api_status_message = "Authentication token has expired"