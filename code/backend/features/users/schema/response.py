"""
/features/users/schema/response.py

Response schema for the 'users' feature.
"""

# Importing the necessary modules
from datetime import datetime 
from pydantic import BaseModel, field_validator
from typing import Optional

# Importing from local modules
from features.users.exceptions import InvalidUserType

class UserResponse(BaseModel):
    user_id: int 
    username: str
    email: str
    first_name: str
    last_name: str
    user_type: str
    is_active: bool
    role_id: Optional[int] = None
    supervisor_id: Optional[int] = None
    created_at: datetime
    created_by: Optional[int] = None
    updated_at: Optional[datetime] = None
    updated_by: Optional[int] = None

    @field_validator('user_type')
    @classmethod
    def validate_user_type(cls, v):
        if v not in ['Human', 'AI Agent']:
            raise InvalidUserType()
        return v