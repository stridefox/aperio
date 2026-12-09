# features/research/interfaces.py
# Interfaces / abstract base classes for the 'research' feature.
# Status: placeholder - not implemented yet.


from pymysql.connections import Connection
from typing import Protocol, runtime_checkable

from core.response_model import ResponseModel
from features.research.schema.response import ResearchActResponse


@runtime_checkable
class ResearchInterface(Protocol):

    @property
    def purpose(self) -> str:
        """
        Identifies the purpose of the service implementing this interface.
        """
        ...

    def create_research_project(self, db: Connection, research_data: dict) -> ResponseModel[ResearchActResponse]:
        """
        Creates a new research project in the database.

        Args:
            db (Connection): The database connection object.
            research_data (dict): A dictionary containing the research project data to be created. Validation of the data should be performed before calling this method. 
        """

    def update_research_project(self, db: Connection, project_id: int, updated_data: dict) -> ResponseModel[ResearchActResponse]:
        """
        Updates an existing research project in the database.

        Args:
            db (Connection): The database connection object.
            project_id (int): The unique identifier of the research project to update.
            updated_data (dict): A dictionary containing the updated research project data. Validation of the data should be performed before calling this method. 
        """

    def get_research_project(self, db: Connection, project_id: int) -> ResponseModel[ResearchActResponse]:
        """
        Retrieves research project details from the database based on provided project_id.

        Args:
            db (Connection): The database connection object.
            project_id (int): The unique identifier of the research project to retrieve.
        """

    def delete_research_project(self, db: Connection, project_id: int) -> ResponseModel[ResearchActResponse]:    
        """
        Deletes a research project from the database based on provided project_id.

        Args:
            db (Connection): The database connection object.
            project_id (int): The unique identifier of the research project to delete.
        """

    def delete_from_research_project(self, db: Connection, project_id: int, column_values: list) -> ResponseModel[ResearchActResponse]:    
        """
        Deletes specified columns from a research project in the database based on provided project_id.

        Args:
            db (Connection): The database connection object.
            project_id (int): The unique identifier of the research project to delete.
        """    






