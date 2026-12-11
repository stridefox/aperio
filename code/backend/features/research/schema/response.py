# features/research/schema/response.py
# Response schemas / Pydantic models for the 'research' feature.
# Status: placeholder - not implemented yet.

from pydantic import BaseModel
from datetime import datetime
from features.users.schema.response import UserResponse

class ResearchActResponse(BaseModel):
    """
   
    Args:
        started_on (datetime): Start date of project. May be null, will default to current.
        expected_end_time (datetime): Projected end date of project. Not allowed to be null.
        actual_end_time (datetime): Actual end date. May be null.
        is_tentative (bool): Indicates whether project is tentative. Tentative projects are worth setting up even if not fully confirmed.
        started_by (int): user id of the PI.
        project_title (string): Title of the research project.
        description (string): desc or notes
        updated_by (int): last user to edit
        updated_at (datetime): last time of modification
    """
    research_id: int
    started_on: datetime | None
    expected_end_time: datetime
    actual_end_time: datetime | None
    is_tentative: bool | None
    started_by: int 
    project_title: str | None
    description: str | None
    updated_by: int | None
    updated_at: datetime | None

class ProjectPPL(BaseModel):
    """
    List users.

    Args:
     output (list[UserResponse]): list users with builtin response  
    """
    output: list[UserResponse]  

  
