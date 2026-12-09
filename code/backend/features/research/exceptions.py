# features/research/exceptions.py
# Exceptions for the 'research' feature. Each one subclasses core.exceptions.APIException,
# so the handler registered in main.py already handles it.
# Status: placeholder - not implemented yet.

# Importing from local modules 
from core.exceptions import APIException


class NotFound(APIException):
    """
    Raised when a requested research resource is not found in the database.
    """
    api_status_code = 40400
    api_status_message = "Research resource not found"

class InvalidInput(APIException):
    """
    Raised when the input data for a research resource is invalid or malformed.
    """
    api_status_code = 40000
    api_status_message = "Invalid input data for research resource"

class UnauthorizedAccess(APIException):
    """
    Raised when a user attempts to access a research resource without proper authorization.
    """
    api_status_code = 40300
    api_status_message = "Unauthorized access to research resource"        