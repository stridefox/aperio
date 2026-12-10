"""
features/roles/schema/response.py

Implements the response schema for the roles feature.
"""

# Importing the necessary modules 
from datetime import datetime
from pydantic import BaseModel
from typing import List, Optional

from features.permissions.schema.response import PermissionsResponse

# Defining the response schema
class RolesResponse(BaseModel):
    """
    Response schema for roles feature

    Attributes:
        role_id (int): The unique identifier for the role
        role_title (str): The title of the role
        role_description (Optional[str]): The description of the role
        is_critical (bool): Whether the role is critical
        created_at (datetime): The timestamp when the role was created
        created_by (Optional[int]): The user who created the role
        updated_at (Optional[datetime]): The timestamp when the role was last updated
        updated_by (Optional[int]): The user who last updated the role
    """
    role_id: int 
    role_title: str 
    role_description: Optional[str] = None
    is_critical: bool
    created_at: datetime
    created_by: Optional[int] = None
    updated_at: Optional[datetime] = None
    updated_by: Optional[int] = None

class RolesToPermissionsResponse(RolesResponse):
    permission_id: int

class RoleWithPermissionsResponse(RolesResponse):
    permissions: List[PermissionsResponse] = []
