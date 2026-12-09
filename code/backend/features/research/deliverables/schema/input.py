# features/research/deliverables/schema/input.py
# Request (input) schemas / Pydantic models for the 'deliverables' sub-feature.
# Status: placeholder - not implemented yet.

# Importing the necessary modules 
from code.backend.features.research.schema.input import ResearchProject
from pydantic import BaseModel
from typing import Literal
from datetime import datetime

class Deliverable(ResearchProject):
    """
    Takes deliverable_id for children, and enables 

    Args:
        deliverable_id (int): Stores the deliverable id of the deliverable.
    """
    deliverable_id: int



class CreateDeliverableDetails(Deliverable):
    """
    Create a new deliverable for a research project.
    
    Args:
        original_due (datetime): The original due date of the deliverable.
        started_on (datetime): The start date of the deliverable.
        completion_date (datetime): The completion date of the deliverable. May be null.
        title (str): Deliverable title.
        deliverable_desc (str): Description/overview.
        completion_status (Literal[
            "Complete",
            "In-progress",
            "Not started", 
            "Abandoned"
        ])
        notes (str): Further notes. Some changes made by triggered procedures are listed here.
    
    """
    original_due: datetime
    started_on: datetime
    completion_date: datetime
    title: str
    deliverable_desc: str
    completion_status: Literal[
        "Complete",
        "In-progress",
        "Not started", 
        "Abandoned"
    ]
    notes: str



class UpdateDeliverableDetails(Deliverable):
    """
    Update an existing deliverable.

    Args:
        deliverable_id (int): Stores the deliverable id of the deliverable.
        where_clause (str): Specifies the condition to identify which deliverable(s) to update.
        update_data (dict): Contains the fields and their new values to update the deliverable with.
    """ 
    where_clause: str
    update_data: dict


class DeleteDeliverableDetails(Deliverable):
    """
    Delete an existing deliverable.

    Args:
        deliverable_id (int): Stores the deliverable id of the deliverable.
        where_clause (str): Specifies the condition to identify which deliverable(s) to delete.
    """
    where_clause: str