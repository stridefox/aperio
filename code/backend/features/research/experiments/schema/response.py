"""
/features/research/experiments/schema/response.py

Implements the response model for the experiments feature
"""

# Importing the necessary
from pydantic import BaseModel, PositiveInt
from datetime import datetime
from typing import Optional

class ExperimentResponse(BaseModel):
    """
    Provides the experiment details

    Attributes:
        experiment_id (int): experiment's id number
        research_id (int): associated project's id
        deliverable_id (int): associated deliverable's id
        deliverable_title (str): associated deliverable's title
        experiment_title (str): title
        experiment_desc (str): description
        experiment_method (str): method description
        result_count (int): how many results are recorded
        created_at (datetime): time of creation
        created_by (int): user who created it
        updated_by (int): last user to edit
        updated_at (datetime): last time of modification
    """
    experiment_id: int
    research_id: int
    deliverable_id: int
    deliverable_title: Optional[str] = None
    experiment_title: Optional[str] = None
    experiment_desc: Optional[str] = None
    experiment_method: Optional[str] = None
    result_count: int = 0
    created_at: datetime
    created_by: int
    updated_by: Optional[int] = None
    updated_at: Optional[datetime] = None

class ExperimentResultsResponse(BaseModel):
    """
    Provides the experiment results.

    Attributes:
        result_id (PositiveInt): Provides the ID of the result.
        experiment_id (PositiveInt): Provides the ID of the experiment.
        research_id (PositiveInt): Provides the ID of the research project.
        result_value (Optional[float]): Stores the result of the experiment.
        metric (str): Stores the metric type of the value.
        result_desc (Optional[str]): Provides the description of the result.
    """
    result_id: PositiveInt
    experiment_id: PositiveInt
    research_id: PositiveInt
    result_value: Optional[float] = None
    metric: str
    result_desc: Optional[str] = None
