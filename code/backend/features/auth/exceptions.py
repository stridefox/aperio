
"""
/features/auth/exceptions.py

Exceptions for the 'auth' feature. Each one subclasses core.exceptions.APIException,
so the handler registered in main.py already handles it.
"""

# Importing from local modules 
from core.exceptions import APIException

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


class AccountSuspended(APIException):
    api_status_code = 40103
    api_status_message = "This account is suspended or no longer exists"