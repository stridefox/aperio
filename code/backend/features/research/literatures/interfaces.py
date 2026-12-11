# features/research/literatures/interfaces.py
# Interfaces / abstract base classes for the 'research/literatures' feature.



from pymysql.connections import Connection
from typing import Protocol, runtime_checkable
from datetime import datetime
from core.response_model import ResponseModel
from features.research.literatures.schema.response import LiteratureResponse, LiteratureResponseList, AuthorResponse, AuthorResponseList
from features.research.literatures.schema.input import author

@runtime_checkable
class LiteratureInterface(Protocol):

    @property
    def purpose(self) -> str:
        """
        Identifies the purpose of the service implementing this interface.
        """
        ...

    def create_literature(self, db: Connection,
                          doi: str,
                          title: str,
                          deliverable_id: int,
                          authors: list[author],
                          source: str | None = None,
                          ) -> ResponseModel[LiteratureResponse]:
        """
        Creates a new literature entry in the database.

        Args:
            db (Connection): The database connection object.
            doi (str): DOI of the literature entry. Serves as primary key.
            title (str): Title of the literature entry.
            deliverable_id (int): Relevant deliverable.
            authors (list[author]): Authors associated with the literature entry.
            source (str | None): URL, or 'print journal', 'book', or 'conference paper'. Optional.
        """

    def update_literature(self, db: Connection,
                          doi: str,
                          title: str | None = None,
                          source: str | None = None,
                          deliverable_id: int | None = None,
                          authors: list[author] | None = None,
                          ) -> ResponseModel[LiteratureResponse]:
        """
        Updates a specific literature entry. Arguments left as None are not changed.

        Args:
            db (Connection): The database connection object.
            doi (str): The entry to update.
            title (str | None): New title. None leaves it unchanged.
            source (str | None): New source. None leaves it unchanged.
            deliverable_id (int | None): New deliverable. None leaves it unchanged.
            authors (list[author] | None): Replacement author list. None leaves it unchanged.
        """

    def update_authors(self, db: Connection,
                       author_id: int,
                       author_first: str | None = None,
                       author_last: str | None = None,
                       profession: str | None = None,
                       active_since: int | None = None,
                       reference: str | None = None,
                       ) -> ResponseModel[AuthorResponse]:
        """
        Updates a specific author entry. Arguments left as None are not changed.

        Args:
            db (Connection): The database connection object.
            author_id (int): The author entry to update.
            author_first (str | None): New first name. None leaves it unchanged.
            author_last (str | None): New last name. None leaves it unchanged.
            profession (str | None): New profession. None leaves it unchanged.
            active_since (int | None): New active-since year. None leaves it unchanged.
            reference (str | None): New reference. None leaves it unchanged.
        """

    def get_literature(self, db: Connection, doi: str) -> ResponseModel[LiteratureResponse]:
        """
        Retrieves a specific literature entry from the database.
        
        Args:
            db (Connection): The database connection object.
            doi (str): doi (digital object identifier) is given to most written media. Serving as p-key.
        """

      
    def delete_literature(self, db: Connection, doi: str) -> ResponseModel:
        """
        Validates input and deletes a specific literature entry from the database.
        
        Args:
            db (Connection): The database connection object.
            doi (str): doi (digital object identifier) is given to most written media. Serving as p-key.
        
        
        """

    def list_all_literature(self, db: Connection, research_project_id: int) -> ResponseModel[LiteratureResponseList]:
        """
        Lists all literature entries associated with a given research project.

        Args:
            db (Connection): The database connection object.
            research_project_id (int): relevant project.
        
        """
    
    def list_deliverable_literature(self, db: Connection, deliverable_id: int) ->ResponseModel[LiteratureResponseList]:
        """
        Lists all literature entries associated with a given deliverable.
        
        Args:
                db (Connection): The database connection object.
                deliverable_id (int): relevant deliverable.
            
        """

    def search_literature_by_author(self, db: Connection, author_id: int) -> ResponseModel[LiteratureResponseList]:
        """
        Searches for literature entries (database-wide) based author.
        
        Args:
            db (Connection): The database connection object.
            author_id (int): relevant author.
                
        """

    def delete_author(self, db: Connection, author_id: int) -> ResponseModel:
        """
        Deletes a specific author entry from the database.
        
        Args:
            db (Connection): The database connection object.
            author_id (int): relevant author.
        """

    def list_works(self, db: Connection, author_id: int) -> ResponseModel[LiteratureResponseList]:
        """
        Lists titles of all works associated with a given authors.
        
        Args:
            db (Connection): The database connection object.
            author_id (int): relevant author.
             
        """ 

    def find_author(self, db: Connection, fn: str, ln: str) -> ResponseModel[AuthorResponseList]:
        """
        Find author by name.

        Args:
            db (Connection): The database connection object.
            fn (str): relevant author.
            ln (str): relevant author.
        """                                   