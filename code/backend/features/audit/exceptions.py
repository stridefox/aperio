"""
/features/audit/exceptions.py

Exceptions for the 'audit' feature. Each one subclasses core.exceptions.APIException,
so the handler registered in main.py already handles it.
"""

from core.exceptions import APIException

class QueryLogNotFound(APIException):
    """
    Raised when no QueryLog entry has the requested query_id.
    Returned as a 404 with the query_id in the response data.
    """
    api_status_code = 40411
    api_status_message = "Query log entry not found"

class PIIPolicyNotFound(APIException):
    """
    Raised when no PIIPolicies row has the requested policy_id, on a read, update or delete.
    Returned as a 404 with the policy_id in the response data.
    """
    api_status_code = 40412
    api_status_message = "PII policy not found"
