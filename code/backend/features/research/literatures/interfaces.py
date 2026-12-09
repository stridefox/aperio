# features/research/literatures/interfaces.py
# Interfaces / abstract base classes for the 'research/literatures' feature.
# Status: placeholder - not implemented yet.


from pymysql.connections import Connection
from typing import Protocol, runtime_checkable

from core.response_model import ResponseModel
from features.research.literatures.schema.response import LiteratureResponse


@runtime_checkable
class LiteratureInterface(Protocol):

    @property
    def purpose(self) -> str:
        """
        Identifies the purpose of the service implementing this interface.
        """
        ...

    def create_literature(self, db: Connection, literature_data: dict) -> ResponseModel[LiteratureResponse]:
        """Validates input and creates a new literature entry in the database."""

    def get_literature(self, db: Connection, literature_id: int) -> ResponseModel[LiteratureResponse]:
        """Retrieves a specific literature entry from the database."""

    def update_literature(self, db: Connection, literature_id: int, update_data: dict) -> ResponseModel[LiteratureResponse]:
        """Validates input and updates a specific literature entry in the database."""
   
    def delete_literature(self, db: Connection, literature_id: int) -> ResponseModel:
        """Validates input and deletes a specific literature entry from the database."""

    def list_all_literature(self, db: Connection, research_project_id: int) -> ResponseModel:
        """
        Lists all literature entries associated with a given research project.
        """
    
    def list_deliverable_literature(self, db: Connection, deliverable_id: int) -> ResponseModel:
        """
        Lists all literature entries associated with a given deliverable.
        """

    def search_literature(self, db: Connection, search_query: str) -> ResponseModel:
        """Searches for literature entries (database-wide) based on a search query."""

    def update_authors(self, db: Connection, author_id: int, update_data: dict) -> ResponseModel:
        """Validates input and updates a specific author entry in the database."""

    def delete_authors(self, db: Connection, author_id: int) -> ResponseModel:
        """Validates input and deletes a specific author entry from the database."""

    def list_works(self, db: Connection, author_id: int) -> ResponseModel:
        """
        Lists titles of all works associated with a given authors.
        """                                