"""
/permissions/schema/response.py 

Provides the response model for the schema to be returned to the user.
"""
# Importing the necessary modules
from datetime import datetime 
from pydantic import BaseModel 
from typing import Optional

class PermissionsResponse(BaseModel):
    """
    Implements the response model for the permissions schema.

    Attributes:
        permission_id (int): The unique identifier for the permission.
        permission_name (str): The name of the permission.
        permission_description (str): The description of the permission.
        is_critical (bool): Whether the permission can't be deleted.
        created_at (datetime): The timestamp when the permission was created.
        created_by (int): The user who created the permission.
        updated_at (Optional[datetime]): The timestamp when the permission was last updated.
        updated_by (Optional[int]): The user who last updated the permission.
    """
    permission_id: int 
    permission_name: str 
    permission_description: str 
    is_critical: bool = False
    created_at: datetime
    created_by: int 
    updated_at: Optional[datetime] = None
    updated_by: Optional[int] = None

    class Config:
        from_attributes = True