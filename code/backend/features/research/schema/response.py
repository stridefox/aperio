# features/research/schema/response.py
# Response schemas / Pydantic models for the 'research' feature.
# Status: placeholder - not implemented yet.

from pydantic import BaseModel
from datetime import datetime
from typing import Optional


class ResearchActResponse(BaseModel):
    """
    Args:
        research_id (int): Unique id of the project.
        started_on (datetime): Start date of project. May be null, will default to current.
        expected_end_time (datetime): Projected end date of project. Not allowed to be null.
        actual_end_time (datetime): Actual end date. May be null.
        is_tentative (bool): Indicates whether project is tentative. Tentative projects are worth setting up even if not fully confirmed.
        started_by (int): User ID of the PI.
        project_title (string): Title of the research project.
        description (string): Overview description or notes
        updated_by (int): ID of the last user to edit.
        updated_at (datetime): The last time of modification.
    """
    research_id: int
    started_on: datetime
    expected_end_time: datetime
    actual_end_time: Optional[datetime] = None
    is_tentative: bool
    description: Optional[str] = None
    started_by: int
    project_title: str
    updated_by: int
    updated_at: datetime
        


  
