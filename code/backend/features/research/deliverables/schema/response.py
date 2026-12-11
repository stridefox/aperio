# features/research/deliverables/schema/response.py
# Response schemas / Pydantic models for the 'deliverables' sub-feature.
# Status: placeholder - not implemented yet.

from pydantic import BaseModel
from features.users.schema.response import UserResponse
from datetime import datetime

class DeliverableResponse(BaseModel):
    """
   Deliverable details.

   Args:
        deliverable_id INT PRIMARY KEY AUTO_INCREMENT,
        original_due TIMESTAMP NOT NULL,
        started_on TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        completion_date TIMESTAMP,
        title VARCHAR(64) NOT NULL,
        deliverable_desc TEXT,
        completion_status enum(
            "Complete",
            "In-progress",
            "Not started", 
            "Abandoned"
        ) NOT NULL,
        notes TEXT,
        research_id INT NOT NULL,
        updated_by INT,
        updated_at TIMESTAMP
    """
    deliverable_id: int
    research_id: int
    original_due: datetime
    started_on: datetime | None
    completion_date: datetime | None
    completion_status: str
    title: str 
    deliverable_desc: str | None
    updated_by: int | None
    updated_at: datetime | None
    notes: str | None

class DeliverableResponseList(BaseModel):
    """
    List deliverables.

    Args:
     output (list[DeliverableResponse]): list users with builtin response  
    """
    output: list[DeliverableResponse]  
    
class DUserList(BaseModel):
    """
    List users.

    Args:
     output (list[UserResponse]): list users with builtin response  
    """
    output: list[UserResponse]  

