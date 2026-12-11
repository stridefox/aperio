# features/research/deliverables/schema/input.py
# Request (input) schemas / Pydantic models for the 'deliverables' sub-feature.


# Importing the necessary modules 
from pydantic import BaseModel, TypeAdapter, Field, field_validator, PositiveInt, ValidationInfo
from typing import Any, Annotated, Literal
from datetime import datetime
from fastapi import HTTPException

DELIVERABLEDETAILS_COLTYPES = {
        'research_id': TypeAdapter(PositiveInt),
        'original_due': TypeAdapter(datetime),
        'started_on': TypeAdapter(datetime | None),
        'completion_date': TypeAdapter(datetime | None),
        'title': TypeAdapter(Annotated[str, Field(min_length=1, max_length=64)]),
        'deliverable_desc': TypeAdapter(str | None),
        'completion_status': TypeAdapter(Literal[
                    "Complete",
                    "In-progress",
                    "Not started", 
                    "Abandoned"]),
        'notes': TypeAdapter(str | None)
}

class BaseDeliverable(BaseModel):
    """
    Deliverable.

    Args:
        research_id (int): Stores the research project id of the deliverable.
        original_due (datetime): The original due date of the deliverable.
        started_on (datetime): The start date of the deliverable.
        completion_date (datetime): The completion date of the deliverable. May be null.
        title (str): Deliverable title.
        deliverable_desc (str): Description/overview.
        completion_status (str)
        notes (str): Further notes. Some changes made by triggered procedures are listed here.        
    """
    research_id: PositiveInt
    original_due: datetime
    started_on: datetime | None = None
    completion_date: datetime | None = None
    title: Annotated[str, Field(min_length=1, max_length=64)]
    deliverable_desc: str| None = None
    completion_status: Literal[
                    "Complete",
                    "In-progress",
                    "Not started", 
                    "Abandoned"]
    notes: str| None = None



class CreateDeliverableDetails(BaseDeliverable):
    """
    Create a new deliverable for a research project.
    """
    pass



class UpdateDeliverableDetails(BaseModel):
    """
    Update an existing deliverable.

    Args:
        deliverable_id (int): Stores the deliverable id of the deliverable.
        column_name (str): the name of the field to be updated
        new_value (Any): the new value of the field
    """ 
    deliverable_id: PositiveInt
    column_name: str
    new_value: Any

    @field_validator("column_name")
    @classmethod
    def valid_column(cls, v: str) -> str:
            if v not in DELIVERABLEDETAILS_COLTYPES:
                raise ValueError(f"Unknown column '{v}'")
            return v  
    
    @field_validator("new_value")
    @classmethod
    def valid_value(cls, value, v: ValidationInfo):
            column_name = v.data.get("column_name")
            if column_name not in DELIVERABLEDETAILS_COLTYPES:
                raise ValueError(f"Unknown column '{column_name}'")
    
            expected_type = DELIVERABLEDETAILS_COLTYPES[column_name]
    
            try: 
                return expected_type.validate_python(value)
            except Exception as e:
                raise HTTPException(status_code=422, detail=str(e))  
    


class DeleteDeliverableDetails(BaseModel):
    """
    Delete an existing deliverable.

    Args:
        deliverable_id (int): Stores the deliverable id of the deliverable.
    """
    deliverable_id: PositiveInt

class AssignTask(BaseModel):
    """
    Assign a task.

    Args:
        deliverable_id (int): Stores the deliverable id of the deliverable.
        user_id (int): stores user id
    """
    deliverable_id: PositiveInt
    user_id: PositiveInt

class DeassignTask(BaseModel):
    """
    Remove a task assignment.
    
    Args:
        deliverable_id (int): Stores the deliverable id of the deliverable.
        user_id (int): stores user id
    """
    deliverable_id: PositiveInt
    user_id: PositiveInt
   