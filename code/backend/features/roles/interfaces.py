"""
/features/roles/interface.py 

Implements the contract necessary for the roles feature. 
"""

# Importing the necessary modules
from pymysql.connections import Connection
from typing import Protocol, List, runtime_checkable

# Importing from local modules 
from core.response_model import ResponseModel
from features.auth.schema.input import UserInformation
from features.roles.schema.input import RolesInput
from features.roles.schema.response import RolesResponse, RoleWithPermissionsResponse

@runtime_checkable
class RolesInterface(Protocol):

    def purpose(self) -> str:
        """
        Identifies the purpose of implementing the interface.
        """

    def add_new_role(
        self, 
        role_info: RolesInput, 
        user_info: UserInformation,
        db: Connection,
        request_id: str
    ) -> ResponseModel[RolesResponse]:
        """
        Adds a new role to the system. 

        Args:
            role_info (RolesInput): The role information to add.
            user_info (UserInformation): The logged-in user adding the role.
            db (Connection): The database connection.
            request_id (str): The ID of the request.

        Returns:
            ResponseModel[RolesResponse]: The added role and its permissions.
        """
        
    def get_all_roles(
        self, 
        db: Connection,
        request_id: str,
        limit: int = 10, 
        skip: int = 0
    ) -> ResponseModel[List[RolesResponse]]:
        """
        Provides information about the roles used by the platform. 

        Args: 
            db (Connection): The database connection.
            request_id (str): The ID of the request.
            limit (int): The maximum number of roles to return.
            skip (int): The number of roles to skip.

        Returns:
            ResponseModel[List[RolesResponse]]: List of roles available in the system.
        """

    def get_role(
        self,
        role_id: int,
        db: Connection,
        request_id: str
    ) -> ResponseModel[RoleWithPermissionsResponse]:
        """
        Provides a role and the permissions it grants.

        Args:
            role_id (int): The ID of the role.
            db (Connection): The database connection.
            request_id (str): The ID of the request.

        Returns:
            ResponseModel[RoleWithPermissionsResponse]: The role and its permissions.
        """

    def delete_role(
        self, 
        role_id: int, 
        db: Connection, 
        request_id: str
    ) -> ResponseModel[RolesResponse]:
        """
        Deletes a role from the system. 

        Args:
            role_id (int): The ID of the role to delete.
            db (Connection): The database connection.
            request_id (str): The ID of the request.

        Returns:
            ResponseModel[RolesResponse]: The deleted role information.
        """
