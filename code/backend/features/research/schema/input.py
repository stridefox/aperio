# features/research/schema/input.py
# Request (input) schemas / Pydantic models for the 'research' feature.
# Status: placeholder - not implemented yet.

"""
/features/research/schema/input.py

Provides the input models needed for research
"""

# Importing the necessary modules 
from pydantic import BaseModel, Field, PositiveInt
from typing import Annotated, Optional
from datetime import datetime


class ResearchProject (BaseModel):
    """
    Hold research project.

    Args:
        started_on (datetime): Start date of project. May be null, will default to current.
        expected_end_time (datetime): Projected end date of project. Not allowed to be null.
        actual_end_time (datetime): Actual end date. May be null.
        is_tentative (bool): Indicates whether project is tentative. Tentative projects are worth setting up even if not fully confirmed.
        started_by (int): user id of the PI.
        project_title (string): Title of the research project.
        description (string): desc or notes
    """
    started_on: Optional[datetime] = None
    expected_end_time: datetime
    actual_end_time: Optional[datetime] = None
    is_tentative: Optional[bool] = None
    started_by: int 
    project_title: Optional[Annotated[str, Field(min_length=1,max_length=50)]] = None
    description: Optional[str] = None

class UserToProject(BaseModel):
    """
    Assign a task.

    Args:
        research_id (int): Stores the research id of the deliverable.
        user_id (int): stores user id
    """
    research_id: PositiveInt
    user_id: PositiveInt


    