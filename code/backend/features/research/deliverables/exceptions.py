"""
/features/research/deliverables/exceptions.py

Implements the exceptions needed for the deliverables features.
"""

# Importing from local modules 
from core.exceptions import APIException

class IncorrectCompletionStatus(APIException):
    """
    Exception to handle incorrect completion status 
    """
    api_status_code = 40600
    api_status_message = "The provided status code does not match the available values."

class DeliverableCreationError(APIException):
    """
    Exception raised when a deliverable could not be added.
    """
    api_status_code = 50000
    api_status_message = "There was an issue in adding the deliverable."

class TaskAlreadyAssigned(APIException):
    """
    Exception raised when a user is already assigned to the deliverable.
    """
    api_status_code = 40900
    api_status_message = "The user is already assigned to this deliverable."

class TaskAssignmentNotFound(APIException):
    """
    Exception raised when the user is not assigned to the deliverable.
    """
    api_status_code = 40400
    api_status_message = "The user is not assigned to this deliverable."