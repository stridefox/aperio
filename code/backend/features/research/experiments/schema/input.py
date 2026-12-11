"""
/features/research/experiments/schema/input.py

Implements the input schema for the experiments feature
"""

# Importing the necessary modules 
from pydantic import BaseModel
from typing import Optional

class ExperimentInput(BaseModel):
    """
    Provides the input schema to add experiment info. 

    Attributes: 
        research_id (int): Provides the ID of the research project.
        deliverable_id (int): Provides the ID of the associated deliverable.
        experiment_title (str): Provides the title of the experiment.
        experiment_desc (Optional[str]): Provides the description of the experiment. 
        experiment_method (Optional[str]): Provides the method for the experiment. 
    """
    research_id: int 
    deliverable_id: int 
    experiment_title: str 
    experiment_desc: Optional[str] = None
    experiment_method: Optional[str] = None 

class ExperimentResultsInput(BaseModel):
    """
    Provides the input schema for the experiment results. 

    Attributes: 
        research_id (int): Provides the ID of the research project.
        result_value (float): the outcome of the experiment.
        metric (str): The metric unit of the experiment value. 
        result_desc (Optional[str]): Provides the description of the result.
    """
    research_id: int
    result_value: float 
    metric: str
    result_desc: Optional[str] = None