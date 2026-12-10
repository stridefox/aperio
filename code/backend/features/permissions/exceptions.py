"""
/features/permissions/exceptions.py

Implements the exceptions for the permissions feature
"""

# Importing from local modules 
from core.exceptions import APIException

class PermissionNotFound(APIException):
    """
    Raised when the permissions are not present. 
    """
    api_status_code = 40400
    api_status_message = "Permission was not found"