"""
/features/research/deliverables/schema/input.py

Implements the schema for the deliverables feature
"""

# Importing the necessary modules 
from pydantic import BaseModel, Field, field_validator, PositiveInt
from typing import Any, Annotated, Literal, Optional
from datetime import datetime

# Importing from local modules 
from features.research.deliverables.exceptions import IncorrectCompletionStatus

class DeliverableInput(BaseModel):
    """
    Input schema for the deliverable feature

    Args:
        research_id (int): Stores the research project id of the deliverable.
        original_due (datetime): The original due date of the deliverable.
        started_on (datetime): The start date of the deliverable.
        completion_date (datetime): The completion date of the deliverable. May be null.
        title (str): Deliverable title.
        deliverable_desc (str): Description/overview.
        completion_status (str)
        notes (str): Further notes. Some changes made by triggered procedures are listed here.        
    """
    research_id: PositiveInt
    original_due: datetime
    completion_date: Optional[datetime] = None
    title: Annotated[str, Field(min_length=1, max_length=64)]
    deliverable_desc: Optional[str] = None
    completion_status: str
    notes: Optional[str] = None

    @field_validator("completion_status")
    def validate_completion_status(cls, v):
        outcomes = ["Complete", "In-progress", "Not started", "Abandoned"]
        
        if v not in outcomes: 
            raise IncorrectCompletionStatus()

        return v

class TaskAssignment(BaseModel):
    """
    Schema represents a task assignment.

    Attributes:
        user_id (PositiveInt): Provides the ID of the user.
        deliverable_id (PositiveInt): Provides the ID of the deliverable.
    """
    user_id: PositiveInt
    deliverable_id: PositiveInt
