# features/research/deliverables/interfaces.py
# Interfaces / abstract base classes for the 'deliverables' sub-feature.
# Status: placeholder - not implemented yet.

from pymysql.connections import Connection
from typing import Protocol, runtime_checkable, Any

from core.response_model import ResponseModel
from features.research.deliverables.schema.response import DeliverableResponse, DeliverableResponseList, DUserList


@runtime_checkable
class DeliverableInterface(Protocol):

    @property
    def purpose(self) -> str:
        """
        Identifies the purpose of the service implementing this interface.
        """
        ...

    def create_deliverable(self, db: Connection, research_id: int, request_id: str, deliverable_data: dict) -> ResponseModel[DeliverableResponse]:
        """
        Validates input and creates a new deliverable entry in the database.

        Args:
            db (Connection): The database connection object.
            deliverable_data(dict): cols to values
        """

    def update_deliverable(self, db: Connection, deliverable_id: int, request_id: str, column_name: str, new_value: Any) -> ResponseModel:
        """
        Validates input and updates a deliverable entry in the database.

        Args:
            db (Connection): The database connection object.
            deliverable_id (int): deliverable id  
            column_name (str): Column to change
            new_value (Any): New value   
        """

    def delete_deliverable(self, db: Connection, deliverable_id: int, request_id: str) -> ResponseModel:
        """
        Deletes deliverable by id.
    
        Args:
            db (Connection): The database connection object.
            deliverable_id (int): deliverable id    
        """

    def get_deliverable(self, db: Connection, deliverable_id: int, request_id: str) -> ResponseModel[DeliverableResponse]:
        """
        Return deliverable details.

        Args:
            db (Connection): The database connection object.
            deliverable_id (int): deliverable id
        """


    def assign_task(self, db: Connection, deliverable_id: int, user_id: int, request_id: str) -> ResponseModel:
        """
        Assign a deliverable to a user.

        Args:
            db (Connection): The database connection object.
            deliverable_id (int): deliverable id
            user_id (int): user id
        """

    def deassign_task(self, db: Connection, deliverable_id: int, user_id: int, request_id: str) -> ResponseModel:
        """
        Remove the assignment of a deliverable from a user.
        
        Args:
            db (Connection): The database connection object.
            deliverable_id (int): deliverable id
        """

    def list_deliverables(self, db: Connection, research_id: int, request_id: str) -> ResponseModel[DeliverableResponseList]:
            """
            List a project's deliverables.
            
            Args:
                db (Connection): The database connection object.
                research_id (int): the project's id
                user_id (int): user id
            """


    def list_assignees(self, db: Connection, deliverable_id: int, request_id: str) -> ResponseModel[DUserList]:
            """
            List a deliverable's assignees.

            Args:
                db (Connection): The database connection object.
                deliverable_id (int): deliverable id
            """


    def deassign_task(self, db: Connection, deliverable_id: int, user_id: int, request_id: str) -> ResponseModel:
            """
            Remove the assignment of a deliverable from a user.
            
            Args:
                deliverable_id (int): deliverable id
                user_id (int): user id
            """                    
   
   