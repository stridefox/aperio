# features/research/interfaces.py
# Interfaces / abstract base classes for the 'research' feature.
# Status: placeholder - not implemented yet.


from pymysql.connections import Connection
from typing import Protocol, runtime_checkable, List
from core.response_model import ResponseModel
from features.research.schema.response import ResearchActResponse
from features.research.schema.input import ResearchProject, UserToProject
from features.users.schema.response import UserResponse


@runtime_checkable
class ResearchInterface(Protocol):

    @property
    def purpose(self) -> str:
        """
        Identifies the purpose of the service implementing this interface.
        """
        ...

    def create_research_project(self, db: Connection, request_id: str, project: ResearchProject) -> ResponseModel:
        """
        Creates a new research project in the database.

        Args:
            db (Connection): The database connection object.
            request_id (str): ID of the request. 
            project (ResearchProject): Project data
        """

    def update_research_project(self, db: Connection, request_id: str, project_id: int, project: ResearchProject) -> ResponseModel:
        """
        Updates an existing research project in the database.

        Args:
            db (Connection): The database connection object.
            request_id (str): ID of the request. 
            project_id (int): Specific project to update.
            project (ResearchProject): Project data 
        """

    def get_research_project(self, db: Connection, request_id: str, project_id: int) -> ResponseModel[ResearchActResponse]:
        """
        Retrieves research project details from the database based on provided project_id.

        Args:
            db (Connection): The database connection object.
            request_id (str): ID of the request. 
            project_id (int): Specific project to update.
        """

    def delete_research_project(self, db: Connection, request_id: str, project_id: int) -> ResponseModel:    
        """
        Deletes a research project from the database based on provided project_id.

        Args:
            db (Connection): The database connection object.
            request_id (str): ID of the request. 
            project_id (int): The unique identifier of the research project to delete.
        """

    def assign_user(self, db: Connection, request_id: str, map: UserToProject) -> ResponseModel:
        """
        Assign a project to a user.

        Args:
            db (Connection): The database connection object.
            request_id (str): THe specific request id.
            map (UserToProject): mapping details.
        """

    def deassign_user(self, db: Connection, request_id: str, map: UserToProject) -> ResponseModel:
        """
        Remove the assignment of a project from a user.
        
        Args:
            db (Connection): The database connection object.
            request_id (str): THe specific request id.
            map (UserToProject): mapping details.
        """

    def list_user(self, db: Connection, project_id: int, request_id: str, skip: int = 0, limit: int = 15) -> ResponseModel[List[UserResponse]]:
        """
        List team of a project.

        Args:
            db (Connection): The database connection object.
            request_id (str): The specific request id.
            project_id (int): research id
        """

    

