# features/research/schema/input.py
# Request (input) schemas / Pydantic models for the 'research' feature.
# Status: placeholder - not implemented yet.

"""
/features/research/schema/input.py

Provides the input models needed for research
"""

# Importing the necessary modules 
from pydantic import BaseModel
from datetime import datetime

class  ResearchProject (BaseModel):
    """
    Collects research id for all children.

    Args: 
        research_id (int): Stores the research id of the project.
    """
    research_id: int



class  CreateResearchProject (ResearchProject):
    """
    Creates a new research project.

    Args:
    started_on (datetime): Start date of project. May be null, will default to current.
    expected_end_time (datetime): Projected end date of project. Not allowed to be null.
    actual_end_time (datetime): Actual end date. May be null.
    is_tentative (bool): Indicates whether project is tentative. Tentative projects are worth setting up even if not fully confirmed.
    started_by (int): user id of the PI.
    project_title (string): Title of the research project.
    """
    started_on: datetime
    expected_end_time: datetime
    actual_end_time: datetime
    is_tentative: bool
    started_by: int
    project_title: str


class  UpdateResearchProject (ResearchProject):
    """
    Updates an existing research project.

    Args:
        research_id (int): Stores the research id of the project.
        column_values (dict): Contains the columns and their new values to update the research project with.
        where_clause (str): Specifies the condition to identify which research project(s) to update.
    """
    new_values: dict
    where_clause: str
  

class  DeleteResearchProject (ResearchProject):
    """
    Deletes from an existing research project.

    Args:
        research_id (int): Stores the research id of the project.
        column_values (list): Contains the columns to delete FROM
        where_clause (str): Specifies the condition to identify which research project(s) to delete.
    """  
    column_values: list
    where_clause: str
    