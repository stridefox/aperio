# features/research/literatures/exceptions.py
# Exceptions for the 'literatures' feature. Each one subclasses core.exceptions.APIException,
# so the handler registered in main.py already handles it.

from core.exceptions import APIException


class LiteratureNotFound(APIException):
    """
    Raised when no literature entry has the given DOI.
    """
    api_status_code = 40420
    api_status_message = "Literature entry not found"

class AuthorNotFound(APIException):
    """
    Raised when no author has the given ID.
    """
    api_status_code = 40421
    api_status_message = "Author not found"

class DeliverableNotFound(APIException):
    """
    Raised when a literature entry refers to a deliverable that doesn't exist.
    """
    api_status_code = 40422
    api_status_message = "Deliverable not found"

class AttributionNotFound(APIException):
    """
    Raised when removing an attribution that doesn't exist.
    """
    api_status_code = 40423
    api_status_message = "This author is not attributed to this literature entry"

class AttributionExists(APIException):
    """
    Raised when attributing an author to a literature entry twice.
    """
    api_status_code = 40920
    api_status_message = "This author is already attributed to this literature entry"

class NoAuthorName(APIException):
    """
    Raised when an author search gives neither a first nor a last name.
    """
    api_status_code = 40020
    api_status_message = "Give a first name, a last name or both"
