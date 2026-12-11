"""
/features/research/deliverables/schema/response.py

Implements the response model for the deliverables feature.
"""

# Importing the necessary modules
from datetime import datetime
from pydantic import BaseModel, PositiveInt
from typing import Optional

class DeliverablesResponse(BaseModel):
    """
    Deliverable details.

    Args:
        deliverable_id (PositiveInt): Provides the ID of the deliverable.
        original_due (datetime): Provides the due date of the deliverable.
        started_on (datetime): Provides the starting date of the deliverable.
        completion_date (datetime): Provides the completion date of the deliverable.
        title (str): Provides the title of the deliverable.
        deliverable_desc (Optional[str]): Provides the description of the deliverable.
        completion_status (str): Provides the completion status of the deliverable. 
                                 field_validator checks if it conforms to the categories.
        notes (Optional[str]): Provides the notes of the deliverable, to be marked for the team.
        created_by (int): Provides the ID of the user that defined the deliverable.
        created_at (datetime): Provides the creation timestamp of the deliverable.
        updated_by (int): Provides the ID of the last user to update.
        updated_at (datetime): Provides the timestamp in which the updation occured. 
    """
    deliverable_id: PositiveInt
    research_id: PositiveInt
    original_due: datetime
    started_on: datetime
    completion_date: Optional[datetime] = None
    completion_status: str
    title: str 
    deliverable_desc: Optional[str] = None
    notes: Optional[str] = None
    created_at: datetime
    created_by: int
    updated_by: Optional[int] = None
    updated_at: Optional[datetime] = None

class ResearchUserResponse(BaseModel):
    """
    Provides information about a user involved in the deliverable

    Attributes:
        user_id (int): Provides the ID of the user. 
        username (str): Provides the username of the user.
        first_name (str): Provides the first name of the user.
        last_name (str): Provides the last name of the user.
        user_type (str): Provides the user type of the user.
    """
    user_id: int 
    username: str
    first_name: str
    last_name: str
    user_type: str