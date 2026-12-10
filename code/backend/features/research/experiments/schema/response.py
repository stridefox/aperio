# features/research/experiments/schema/response.py
# Response schemas / Pydantic models for the 'research/experiments' feature.

from pydantic import BaseModel
from datetime import datetime
from typing import Any

class ExperimentResponse(BaseModel):
    """
   Return ExperimentDetails entry data.

   Args:
        experiment_id (int): experiment's id number
        research_id (int): associated project's id
        deliverable_id (int): associated deliverable's id
        experiment_title (str): title
        experiment_desc (str): description
        experiment_method (str): method description
        updated_by (int): last user to edit
        updated_at (datetime): last time of modification
    """
    experiment_id: int
    research_id: int
    deliverable_id: int
    experiment_title: str | None
    experiment_desc: str | None
    experiment_method: str | None
    updated_by: int | None
    updated_at: datetime | None

class ExperimentQueryResponse(BaseModel):
    """
    Return query output data.

    Args:
        output (list[dict[str, Any]]): query output
    """
    output: list[dict[str, Any]]