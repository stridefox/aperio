# features/research/experiments/schema/input.py
# Request (input) schemas / Pydantic models for the 'research/experiments' feature.



# Importing the necessary modules 
from fastapi import HTTPException
from pydantic import BaseModel, field_validator, Field, PositiveInt, TypeAdapter, ValidationInfo
from typing import Annotated, Any
from decimal import Decimal

EXPERIMENTDETAILS_COLTYPES = {
    'experiment_title' : TypeAdapter(Annotated[str, Field(min_length=1, max_length=45)]),
    'experiment_desc' : TypeAdapter(str),
    'experiment_method' : TypeAdapter(str)
}

EXPERIMENTRESULTS_COLTYPES = {
    'experiment_id' :TypeAdapter(PositiveInt),
    'result_value' : TypeAdapter(Annotated[Decimal, Field(max_digits=10, decimal_places=2)]),
    'metric' : TypeAdapter(Annotated[str, Field(min_length=1, max_length=10)]),
    'result_desc' : TypeAdapter(str)
}

class BaseExperimentDetails(BaseModel):
    """
    ExperimentData fields.

    Args: 
        research_id (PositiveInt): relevant research project id.
        deliverable_id (PositiveInt): relevant deliverable project id.
        experiment_title (str): experiment title.
        experiment_desc (str): a description of the experiment.
        experiment_method (str): an overview-level description of the experiment method/design.
    """
    research_id: PositiveInt
    deliverable_id: PositiveInt
    experiment_title: Annotated[str, Field(min_length=1,max_length=45)]
    experiment_desc: str
    experiment_method: str

class CreateExperimentDetails(BaseExperimentDetails):
    """
    Create a new experiment for a research project.
    """
    pass

class UpdateExperimentDetails(BaseModel):
    """
    Update experiment details.

    Args:
        column_name (str): the name of the field to be updated
        new_value (Any): the new value of the field
        experiment_id (int): the exact experimentdetails entry to be updated

    """
    column_name: str
    new_value: Any
    experiment_id: PositiveInt

    @field_validator("column_name")
    @classmethod
    def valid_column(cls, v: str) -> str:
        if v not in EXPERIMENTDETAILS_COLTYPES:
            raise ValueError(f"Unknown column '{v}'")
        return v  

    @field_validator("new_value")
    @classmethod
    def valid_value(cls, value, v: ValidationInfo):
        column_name = v.data.get("column_name")
        if column_name not in EXPERIMENTDETAILS_COLTYPES:
            raise ValueError(f"Unknown column '{column_name}'")

        expected_type = EXPERIMENTDETAILS_COLTYPES[column_name]

        try: 
            return expected_type.validate_python(value)
        except Exception as e:
            raise HTTPException(status_code=422, detail=str(e))  

    
class DeleteExperimentDetails(BaseModel):
    """
    Delete experimentdetails entry.

    Args:
        experiment_id (int): the relevant entry

    """
    experiment_id: PositiveInt


class BaseExperimentData(BaseModel):
    """
    Base ExperimentResults.

    Args:
        experiment_id (int): the relevant entry of experimentdetails
        research_id (int): the relevant project 
        result_value (Decimal): a numeric value  
        metric (str): a 10-char max metric
        result_desc (str): notes
    """
    experiment_id: PositiveInt
    research_id: PositiveInt
    result_value: Annotated[Decimal, Field(max_digits=10, decimal_places=2)]
    metric: Annotated[str, Field(min_length=1, max_length=10)]
    result_desc: str


class CreateExperimentData(BaseExperimentData):
    """
    Create call.
    """    
    pass

class UpdateExperimentData(BaseModel):
    """
    Modifying data based on the provided where clause and column name.

    Args: 
        experiment_id (int): relevant experiment to delete data from
        where_clause (str): Stores the where clause for the update operation.
        column_name (str): Stores the name of the single column to be updated. 
        new_value (Any): Stores the new value to be set for the specified column.
    """
    where_clause: str
    column_name: str
    new_value: Any
    experiment_id: PositiveInt

    @field_validator("column_name")
    @classmethod
    def valid_column(cls, v: str) -> str:
        if v not in EXPERIMENTRESULTS_COLTYPES:
            raise ValueError(f"Unknown column '{v}'")
        return v 
         
    @field_validator("new_value")
    @classmethod
    def valid_value(cls, value, v: ValidationInfo):
        column_name = v.data.get("column_name")
        if column_name not in EXPERIMENTRESULTS_COLTYPES:
            raise ValueError(f"Unknown column '{column_name}'")

        expected_type = EXPERIMENTRESULTS_COLTYPES[column_name]

        try: 
            return expected_type.validate_python(value)
        except Exception as e:
            raise HTTPException(status_code=422, detail=str(e))  

    



class DeleteExperimentData(BaseModel):
    """
    Removing data based on the provided where clause.

    Args: 
        where_clause (str): Stores the where clause for the delete operation.
        experiment_id (int): relevant experiment to delete data from
    """
    where_clause: str
    experiment_id: PositiveInt


  