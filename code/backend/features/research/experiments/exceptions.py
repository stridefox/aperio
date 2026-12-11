# features/research/experiments/exceptions.py
# Exceptions for the 'experiments' feature. Each one subclasses core.exceptions.APIException,
# so the handler registered in main.py already handles it.

from core.exceptions import APIException


class ExperimentNotFound(APIException):
    """
    Raised when no experiment has the given ID.
    """
    api_status_code = 40430
    api_status_message = "Experiment not found"

class ResultNotFound(APIException):
    """
    Raised when no experiment result has the given ID.
    """
    api_status_code = 40431
    api_status_message = "Experiment result not found"

class DeliverableNotFound(APIException):
    """
    Raised when an experiment refers to a deliverable that doesn't exist.
    """
    api_status_code = 40432
    api_status_message = "Deliverable not found"

class ProjectNotFound(APIException):
    """
    Raised when listing the experiments of a project that doesn't exist.
    """
    api_status_code = 40433
    api_status_message = "Research project not found"

class DeliverableNotInProject(APIException):
    """
    Raised when an experiment's deliverable belongs to a different project than the experiment.
    """
    api_status_code = 40030
    api_status_message = "The deliverable doesn't belong to this research project"
