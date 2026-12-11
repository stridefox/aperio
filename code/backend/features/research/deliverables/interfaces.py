"""
/features/research/deliverables/interfaces.py

Implements the interface for the deliverables feature.
"""

# Importing the necessary modules
from pymysql.connections import Connection
from typing import Protocol, runtime_checkable, List

# Importing from local modules
from core.response_model import ResponseModel
from features.auth.schema.input import UserInformation
from features.research.deliverables.schema.input import DeliverableInput, TaskAssignment
from features.research.deliverables.schema.response import DeliverablesResponse, ResearchUserResponse


@runtime_checkable
class DeliverablesInterface(Protocol):

    @property
    def purpose(self) -> str:
        """
        Identifies the purpose of the service implementing this interface.
        """
        ...

    def create_deliverable(
            self, 
            db: Connection,
            deliverable_data: DeliverableInput,
            user_info: UserInformation,
            request_id: str,
            ) -> ResponseModel[DeliverablesResponse]:
        """
        Validates input and creates a new deliverable entry in the database.

        Args:
            db (Connection): The database connection object.
            deliverable_data (DeliverableInput): The deliverable data to be added.
            user_info (UserInformation): The logged-in user creating the deliverable.
            request_id (str): ID of the request made.
        """

    def update_deliverable(
            self, 
            db: Connection, 
            deliverable_id: int,
            deliverable_data: DeliverableInput,
            user_info: UserInformation,
            request_id: str, 
            ) -> ResponseModel[DeliverablesResponse]:
        """
        Validates input and updates a deliverable entry in the database.

        Args:
            db (Connection): The database connection object.
            deliverable_id (int): The ID of the targetted deliverable.  
            deliverable_data (DeliverableInput): The deliverable data to be updated.
            user_info (UserInformation): The logged-in user updating the deliverable.
            request_id (str): The ID of the request made. 
        """

    def delete_deliverable(
            self, 
            db: Connection, 
            deliverable_id: int, 
            request_id: str
        ) -> ResponseModel[DeliverablesResponse]:
        """
        Deletes deliverable by id.
    
        Args:
            db (Connection): The database connection object.
            deliverable_id (int): deliverable id.    
            request_id (str): The ID of the request made.
        """

    def get_deliverable(
            self, 
            db: Connection, 
            deliverable_id: int, 
            request_id: str
        ) -> ResponseModel[DeliverablesResponse]:
        """
        Return deliverable details.

        Args:
            db (Connection): The database connection object.
            deliverable_id (int): The ID of the deliverable needed for the retrieval.
            request_id (str): The ID of the request made.
        """


    def assign_task(
            self, 
            db: Connection, 
            task_data: TaskAssignment,
            user_info: UserInformation,
            request_id: str
        ) -> ResponseModel:
        """
        Assign a deliverable to a user.

        Args:
            db (Connection): The database connection object.
            task_data (TaskAssignment): The deliverable and user to assign.
            user_info (UserInformation): The logged-in user making the assignment.
            request_id (str): The ID of the request made.
        """

    def deassign_task(
            self, 
            db: Connection,
            task_data: TaskAssignment,
            request_id: str
        ) -> ResponseModel:
        """
        Remove the assignment of a deliverable from a user.

        Args:
            db (Connection): The database connection object.
            task_data (TaskAssignment): The deliverable and user to unassign.
            request_id (str): The ID of the request made.
        """

    def list_deliverables(
            self, 
            db: Connection, 
            research_id: int,
            request_id: str,
            limit: int = 10,
            skip: int = 0
            ) -> ResponseModel[List[DeliverablesResponse]]:
            """
            List a project's deliverables.
            
            Args:
                db (Connection): The database connection object.
                research_id (int): the project's id
                request_id (str): The ID of the request made.
                limit (int): The maximum number of deliverables to return.
                skip (int): The number of deliverables to skip.

            Returns:
                The page of deliverables, with api_url set to the next page if more remain.
            """


    def list_assignees(
            self, 
            db: Connection, 
            deliverable_id: int, 
            request_id: str, 
            limit: int = 10, 
            skip: int = 0
        ) -> ResponseModel[List[ResearchUserResponse]]:
            """
            List a deliverable's assignees.

            Args:
                db (Connection): The database connection object.
                deliverable_id (int): deliverable id
                request_id (str): The ID of the request made.
                limit (int): The maximum number of assignees to return.
                skip (int): The number of assignees to skip.

            Returns:
                The page of assignees, with api_url set to the next page if more remain.
            """  