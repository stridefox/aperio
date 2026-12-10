"""
/features/permissions/interfaces.py

Implments the interface for the permissions feature
"""

# Importing the necessary modules
from pymysql.connections import Connection 
from typing import Protocol, List, runtime_checkable

# Importing from local modules 
from core.response_model import ResponseModel
from features.permissions.schema.response import PermissionsResponse

@runtime_checkable
class PermissionsInterface(Protocol):
    
    def purpose(self) -> str:
        """
        Returns the purpose of the permissions interface
        """
        pass

    def view_permissions(
        self,
        db: Connection,
        request_id: str,
        limit: int = 10,
        skip: int = 0, 
        
    ) -> ResponseModel[List[PermissionsResponse]]:
        """
        Returns a list of permissions
        """
        pass

