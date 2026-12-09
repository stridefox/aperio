"""
/features/audit/exceptions.py

Exceptions for the 'audit' feature. Each one subclasses core.exceptions.APIException,
so the handler registered in main.py already handles it.
"""

from core.exceptions import APIException

class QueryLogNotFound(APIException):
    api_status_code = 40411
    api_status_message = "Query log entry not found"

class PIIPolicyNotFound(APIException):
    api_status_code = 40412
    api_status_message = "PII policy not found"
