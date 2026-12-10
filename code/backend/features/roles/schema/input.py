"""
/features/roles/schema/input.py 

Implements the input schema for the roles feature
"""

# Importing the necessary modules 
from pydantic import BaseModel
from typing import List

class RolesInput(BaseModel):
    """
    Provides information about a role to be added

    Args: 
        role_title (str): Provides the title of the role. 
        role_description (str): Provides the description of the role.
        is_critical (bool): Determines the necessity of the role
        permissions (List[int]): Provides the permission of the role
    """
    role_title: str 
    role_description: str 
    is_critical: bool
    permissions: List[int]