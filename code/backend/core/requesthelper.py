"""
/core/requesthelper.py

Implements helper utilities for incoming API requests, such as generating a
unique, human-readable request ID using coolname.
"""

# Importing the necessary modules
from coolname import generate_slug
from fastapi import Depends, Request
from typing import Annotated


class RequestIDGenerator:
    """
    Generates a unique, human-readable request ID for an incoming API request.
    """

    @staticmethod
    def generate(request: Request = None) -> str:
        """
        Generates a new request ID using coolname and attaches it to the
        request state when a Request object is present.

        Args:
            request (Request, optional): The incoming FastAPI request.

        Returns:
            str: A unique, human-readable slug (e.g. 'brave-golden-falcon').
        """
        req_id = generate_slug()
        if request is not None:
            request.state.request_id = req_id
        return req_id

    request_id = Annotated[str, Depends(generate)]
