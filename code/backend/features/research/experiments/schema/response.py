# features/research/experiments/schema/response.py
# Response schemas / Pydantic models for the 'research/experiments' feature.
# Status: placeholder - not implemented yet.

from pydantic import BaseModel
from datetime import datetime

class ExperimentResponse(BaseModel):
    """
   Return ExperimentDetails entry data.

   Args:
    experiment_id (int)
    research_id (int)
    deliverable_id (int)
    experiment_title (str)
    experiment_desc (str)
    experiment_method (str)
    created_by (int)
    created_at (datetime)
    updated_by (datetime)
    updated_at (datetime)
    """
    experiment_id: int
    research_id: int
    deliverable_id: int
    experiment_title: str
    experiment_desc: str
    experiment_method: str
    created_by: int
    created_at: datetime
    updated_by: datetime
    updated_at: datetime

class ExperimentQueryResponse(BaseModel):
    """
    Return query output data.

    output (dict): query output
    """
    output: dict