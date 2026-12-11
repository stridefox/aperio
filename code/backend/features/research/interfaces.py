# features/research/interfaces.py
# Interfaces / abstract base classes for the 'research' feature.
# Status: placeholder - not implemented yet.


from pymysql.connections import Connection
from typing import Protocol, runtime_checkable, Any, Optional
from datetime import datetime
from core.response_model import ResponseModel
from features.research.schema.response import ResearchActResponse, ProjectPPL


@runtime_checkable
class ResearchInterface(Protocol):

    @property
    def purpose(self) -> str:
        """
        Identifies the purpose of the service implementing this interface.
        """
        ...

    def create_research_project(self, db: Connection, request_id: str, started_on: Optional[datetime], expected_end_time: datetime, actual_end_time: Optional[datetime], is_tentative: Optional[bool], started_by: Optional[int], project_title: str, description: Optional[str]) -> ResponseModel[ResearchActResponse]:
        """
        Creates a new research project in the database.

        Args:
            db (Connection): The database connection object.
            started_on (datetime): Start date of project. May be null, will default to current.
            expected_end_time (datetime): Projected end date of project. Not allowed to be null.
            actual_end_time (datetime): Actual end date. May be null.
            is_tentative (bool): Indicates whether project is tentative. Tentative projects are worth setting up even if not fully confirmed.
            started_by (int): user id of the PI.
            project_title (string): Title of the research project.
            description (string): desc or notes
        """

    def list_research_projects(self, db: Connection, request_id: str) -> ResponseModel[list[ResearchActResponse]]:
        """
        Lists every research project.

        Args:
            db (Connection): The database connection object.
        """

    def update_research_project(self, db: Connection, request_id: str, project_id: int, column_name: str, new_value: Any) -> ResponseModel[ResearchActResponse]:
        """
        Updates an existing research project in the database.

        Args:
            db (Connection): The database connection object.
            project_id (int): The unique identifier of the research project to update.
            column_name (str): Column to change
            new_value (Any): New value     
        """

    def get_research_project(self, db: Connection, request_id: str, project_id: int) -> ResponseModel[ResearchActResponse]:
        """
        Retrieves research project details from the database based on provided project_id.

        Args:
            db (Connection): The database connection object.
            project_id (int): The unique identifier of the research project to retrieve.
        """

    def delete_research_project(self, db: Connection, request_id: str, project_id: int) -> ResponseModel:    
        """
        Deletes a research project from the database based on provided project_id.

        Args:
            db (Connection): The database connection object.
            project_id (int): The unique identifier of the research project to delete.
        """

    def assign_user(self, db: Connection, project_id: int, user_id: int, request_id: str) -> ResponseModel:
        """
        Assign a project to a user.

        Args:
            db (Connection): The database connection object.
            project_id (int): research id
            user_id (int): user id
        """

    def deassign_user(self, db: Connection, project_id: int, user_id: int, request_id: str) -> ResponseModel:
        """
        Remove the assignment of a project from a user.
        
        Args:
            db (Connection): The database connection object.
            project_id (int): research id
            user_id (int): user id
        """

    def list_user(self, db: Connection, project_id: int, request_id: str) -> ResponseModel[ProjectPPL]:
        """
        List team of a project.

        Args:
            db (Connection): The database connection object.
            project_id (int): research id
        """

    

