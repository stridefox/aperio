# features/research/experiments/schema/input.py
# Request (input) schemas / Pydantic models for the 'research/experiments' feature.
# Status: placeholder - not implemented yet.


# Importing the necessary modules 
from code.backend.features.research.deliverables.schema.input import Deliverable
from pydantic import BaseModel
from typing import Literal

class ExperimentDetails(Deliverable):
    """
    Collects experiment id for all children.

    Args: 
        experiment_id (int): Stores the experiment id of the research.
    """
    experiment_id: int

class CreateExperimentDetails(ExperimentDetails):
    """
    Create a new experiment for a research project.
    Args:
    research_id (int): relevant research project id.
    deliverable_id (int): relevant deliverable project id.
    experiment_title (str): experiment title.
    experiment_desc (str): a description of the experiment.
    experiment_method (str): an overview-level description of the experiment method/design.
    """
    research_id: int
    deliverable_id: int
    experiment_title: str
    experiment_desc: str
    experiment_method: str

class ModifyExperimentDetails(ExperimentDetails):
    """
    Abstract class for modifying data based on the provided where clause and column name.

    Args: 
    where_clause (str): Stores the where clause for the update operation.
    column_name (dict): Stores the name of the columns to be updated.
    """
    where_clause: str
    column_name: dict

class ModifyExperimentData(ExperimentDetails):
    """
    Abstract class for modifying data based on the provided where clause and column name.

    Args: 
    where_clause (str): Stores the where clause for the update operation.
    column_name (str): Stores the name of the single column to be updated. 
    new_value (dict): Stores the new value to be set for the specified column.
    """
    where_clause: str
    column_name: str
    new_value: dict

class ModifyExperimentData(ExperimentDetails):
    """
    Abstract class for modifying data based on the provided where clause and column name.

    Args: 
    where_clause (str): Stores the where clause for the update operation.
    column_name (str): Stores the name of the single column to be updated. 
    """
    where_clause: str
    column_name: str

  