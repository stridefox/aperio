"""
/features/research/experiments/schema/input.py

Implements the input schema for the experiments feature
"""

# Importing the necessary modules
from pydantic import BaseModel, Field, PositiveInt, field_validator
from typing import Annotated, Optional

class ExperimentInput(BaseModel):
    """
    Provides the input schema to add experiment info.

    Attributes:
        research_id (int): Provides the ID of the research project.
        deliverable_id (int): Provides the ID of the associated deliverable. It must belong to research_id.
        experiment_title (str): Provides the title of the experiment.
        experiment_desc (Optional[str]): Provides the description of the experiment.
        experiment_method (Optional[str]): Provides the method for the experiment.
    """
    research_id: PositiveInt
    deliverable_id: PositiveInt
    experiment_title: Annotated[str, Field(min_length = 1, max_length = 45)]
    experiment_desc: Optional[str] = None
    experiment_method: Optional[str] = None

class ExperimentResultsInput(BaseModel):
    """
    Provides the input schema for the experiment results. The research project
    is taken from the experiment the result belongs to.

    Attributes:
        result_value (Optional[float]): the outcome of the experiment.
        metric (str): The metric unit of the experiment value, one of validate_metric's units.
        result_desc (Optional[str]): Provides the description of the result.
    """
    result_value: Optional[Annotated[float, Field(gt = -1e8, lt = 1e8)]] = None
    metric: Annotated[str, Field(min_length = 1, max_length = 10)]
    result_desc: Optional[str] = None

    @field_validator("metric")
    @classmethod
    def normalize_metric(cls, value: str) -> str:
        return value.strip().lower()
