# features/research/experiments/schema/input.py
# Request (input) schemas / Pydantic models for the 'research/experiments' feature.
# Status: placeholder - not implemented yet.


# Importing the necessary modules 
from features.backend.features.research.exceptions import CaughtInjectionlikeBehavior, InvalidInput
from pydantic import BaseModel, field_validator
import re

class BaseExperimentDetails(BaseModel):
    """
    Collects experiment id for all children.

    Args: 
        experiment_id (int): Stores the experiment id of the research.
        research_id (int): relevant research project id.
        deliverable_id (int): relevant deliverable project id.
        experiment_title (str): experiment title.
        experiment_desc (str): a description of the experiment.
        experiment_method (str): an overview-level description of the experiment method/design.
    """
    experiment_id: int
    research_id: int
    deliverable_id: int
    experiment_title: str
    experiment_desc: str
    experiment_method: str

    @field_validator("experiment_title")
    @classmethod
    def valid_column(cls, v: str) -> str:
        if re.search(r";.+", v):
            raise CaughtInjectionlikeBehavior("SQL Injection-like behavior, please reformat.")
        return v

    @field_validator("experiment_desc")
    @classmethod
    def valid_column(cls, v: str) -> str:
        if re.search(r";.+", v):
            raise CaughtInjectionlikeBehavior("SQL Injection-like behavior, please reformat.")
        return v

    @field_validator("experiment_method")
    @classmethod
    def valid_column(cls, v: str) -> str:
        if re.search(r";.+", v):
            raise CaughtInjectionlikeBehavior("SQL Injection-like behavior, please reformat.")
        return v

class CreateExperimentDetails(BaseExperimentDetails):
    """
    Create a new experiment for a research project.
    """
    pass


class UpdateExperimentData(BaseModel):
    """
    Modifying data based on the provided where clause and column name.

    Args: 
    where_clause (str): Stores the where clause for the update operation.
    column_name (str): Stores the name of the single column to be updated. 
    new_value (dict): Stores the new value to be set for the specified column.
    """
    where_clause: str
    column_name: str
    new_value: dict

    @field_validator("where_clause")
    @classmethod
    def valid_column(cls, v: str) -> str:
        if re.search(r";.+", v):
            raise CaughtInjectionlikeBehavior("SQL Injection-like behavior, please reformat.")
        return v

    @field_validator("column_name")
    @classmethod
    def valid_column(cls, v: str) -> str:
        if v not in {"research_id", "deliverable_id", "experiment_title", "experiment_desc", "experiment_method"}:
            raise ValueError(f"Unknown column '{v}'")
        return v  




class DeleteExperimentData(BaseModel):
    """
    Removing data based on the provided where clause.

    Args: 
    where_clause (str): Stores the where clause for the update operation.
    """
    where_clause: str
    
    @field_validator("where_clause")
    @classmethod
    def valid_column(cls, v: str) -> str:
        if re.search(r";.+", v):
            raise CaughtInjectionlikeBehavior("SQL Injection-like behavior, please reformat.")
        return v

  