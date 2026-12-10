"""
Exceptions for the 'users' feature.
"""

# Importing from local modules 
from core.exceptions import APIException

class InvalidUserType(APIException):
    """
    Raised when an invalid user type is provided.
    """
    api_status_code = 40600
    api_status_message = "User type does not conform to the platform."

class UserNotDefined(APIException):
    """
    Raised when the system is unable to create a new user.
    """
    api_status_code = 40000
    api_status_message = "Unable to add user at this time."

class UserUpdateError(APIException):
    """
    Raised when the system is unable to update a user's information or status.
    """
    api_status_code = 40001
    api_status_message = "Unable to update user at this time."

class UserDeleteError(APIException):
    """
    Raised when the system is unable to remove a user.
    """
    api_status_code = 40002
    api_status_message = "Unable to remove user at this time."

class UserNotFoundError(APIException):
    """
    Raised when the requested user(s) cannot be found or viewed.
    """
    api_status_code = 40400
    api_status_message = "Unable to view user at this time."