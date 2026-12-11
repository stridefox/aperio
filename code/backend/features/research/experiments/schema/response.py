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
        experiment_title (str): title
        experiment_desc (str): description
        experiment_method (str): method description
        updated_by (int): last user to edit
        updated_at (datetime): last time of modification
    """
    experiment_id: int
    research_id: int
    deliverable_id: int
    experiment_title: Optional[str] = None
    experiment_desc: Optional[str] = None
    experiment_method: Optional[str] = None
    created_at: datetime 
    created_by: int
    updated_by: Optional[int] = None
    updated_at: Optional[datetime] = None

class ExperimentResultsResponse(BaseModel):
    """
    Provides the experiment results. 

    Attributes: 
        experiment_id (PositiveInt): Provides the ID of the experiment.
        research_id (PositiveInt): Provides the ID of the research project.
        result_value (float): Stores the result of the experiment. 
        metric (str): Stores the metric type of the value.
        result_desc (Optional[str]): Provides the description of the result.
    """
    experiment_id: PositiveInt
    research_id: PositiveInt
    result_value: float
    metric: str 
    result_desc: Optional[str] = None


class ExperimentQueryResponse(BaseModel):
    """
    A single table cell, to be returned as a list.

    Attributes:
        result_value (float): Stores the result of the experiment. 
        metric (str): Stores the metric type of the value.
        result_desc (Optional[str]): Provides the description of the result.
    """
    result_value: float
    metric: str 
    result_desc: Optional[str] = None