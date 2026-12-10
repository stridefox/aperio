"""
features/roles/schema/response.py

Implements the response schema for the roles feature.
"""

# Importing the necessary modules 
from pydantic import BaseModel
from typing import Optional

# Defining the response schema
class RolesResponse(BaseModel):
    """
    Response schema for roles feature

    Attributes:
        role_id (int): The unique identifier for the role
        role_title (str): The title of the role
        role_description (Optional[str]): The description of the role
        is_critical (bool): Whether the role is critical
        created_at (str): The timestamp when the role was created
        created_by (int): The user who created the role
        updated_at (Optional[str]): The timestamp when the role was last updated
        updated_by (Optional[int]): The user who last updated the role
    """
    role_id: int 
    role_title: str 
    role_description: Optional[str] = None
    is_critical: bool
    created_at: str
    created_by: int
    updated_at: Optional[str] = None
    updated_by: Optional[int] = None

class RolesToPermissionsResponse(RolesResponse):
    permission_id: int 
