# features/research/schema/input.py
# Request (input) schemas / Pydantic models for the 'research' feature.
# Status: placeholder - not implemented yet.

"""
/features/research/schema/input.py

Provides the input models needed for research
"""

# Importing the necessary modules 
from pydantic import BaseModel, field_validator, Field, PositiveInt, TypeAdapter, ValidationInfo
from typing import Annotated, Any, Optional
from datetime import datetime

RESEARCHPROJ_COLTYPES = {
    'started_on': TypeAdapter(Optional[datetime]),
    'expected_end_time': TypeAdapter(datetime),
    'actual_end_time': TypeAdapter(Optional[datetime]),
    'is_tentative': TypeAdapter(Optional[bool]),
    'started_by': TypeAdapter(PositiveInt),
    'project_title': TypeAdapter(Optional[Annotated[str, Field(max_length=50)]]),
    'description': TypeAdapter(Optional[str])
}

class  BaseResearchProject (BaseModel):
    """
    Hold research project.

    Args:
    started_on (datetime): Start date of project. May be null, will default to current.
    expected_end_time (datetime): Projected end date of project. Not allowed to be null.
    actual_end_time (datetime): Actual end date. May be null.
    is_tentative (bool): Indicates whether project is tentative. Tentative projects are worth setting up even if not fully confirmed.
    started_by (int): user id of the PI. Defaults to the user creating the project.
    project_title (string): Title of the research project.
    description (string): desc or notes
    """
    started_on: Optional[datetime] = None
    expected_end_time: datetime
    actual_end_time: Optional[datetime] = None
    is_tentative: Optional[bool] = None
    started_by: Optional[PositiveInt] = None
    project_title: Annotated[str, Field(min_length=1, max_length=50)]
    description: Optional[str] = None


class  CreateResearchProject (BaseResearchProject):
    """
    Creates new project.
    """
    pass

class  UpdateResearchProject (BaseModel):
    """
    Updates an existing research project.

    Args:
        research_id (int): Stores the research id of the project.
        column_name (str): the name of the field to be updated
        new_value (Any): the new value of the field
    """
    research_id: int
    column_name: str
    new_value: Any


    @field_validator("column_name")
    @classmethod
    def valid_column(cls, v: str) -> str:
        if v not in RESEARCHPROJ_COLTYPES:
            raise ValueError(f"Unknown column '{v}'")
        return v  

    @field_validator("new_value")
    @classmethod
    def valid_value(cls, value, v: ValidationInfo):
        column_name = v.data.get("column_name")
        if column_name not in RESEARCHPROJ_COLTYPES:
            raise ValueError(f"Unknown column '{column_name}'")

        expected_type = RESEARCHPROJ_COLTYPES[column_name]

        try: 
            return expected_type.validate_python(value)
        except Exception as e:
            raise ValueError(str(e))      

class  DeleteResearchProject (BaseModel):
    """
    Deletes an existing research project.

    Args:
        research_id (int): Stores the research id of the project.
    """  
    research_id: int

class AssignUser(BaseModel):
    """
    Assign a task.

    Args:
        research_id (int): Stores the research id of the deliverable.
        user_id (int): stores user id
    """
    research_id: PositiveInt
    user_id: PositiveInt

class DeassignUser(BaseModel):
    """
    Remove a task assignment.
    
    Args:
        research_id (int): Stores the research id of the deliverable.
        user_id (int): stores user id
    """
    research_id: PositiveInt
    user_id: PositiveInt    
    