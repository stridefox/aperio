# features/research/literatures/interfaces.py
# Interfaces / abstract base classes for the 'research/literatures' feature.



from pymysql.connections import Connection
from typing import Protocol, runtime_checkable, List, Optional
from features.auth.schema.input import UserInformation
from core.response_model import ResponseModel
from features.research.literatures.schema.input import InputLiteratureDetails, AuthorDetails
from features.research.literatures.schema.response import LiteratureResponse, AuthorResponse, WorkResponse

@runtime_checkable
class LiteratureInterface(Protocol):

    @property
    def purpose(self) -> str:
        """
        Identifies the purpose of the service implementing this interface.
        """
        ...

    def create_literature(self, db: Connection,
                          request_id: str,
                          inputinfo: InputLiteratureDetails
                          ) -> ResponseModel[LiteratureResponse]:
        """
        Creates a new literature entry in the database.

        Args:
            db (Connection): The database connection object.
            request_id (str): DOI of the literature entry. Serves as primary key.
            inputinfo (InputLiteratureDetails): The literature input details.
        """

    def update_literature(self, db: Connection,
                          request_id: str,
                          doi: str,
                          inputinfo: InputLiteratureDetails,
                          authors: List[AuthorDetails]
                          ) -> ResponseModel[LiteratureResponse]:
        """
        Validates input and updates a literature entry in the database.

        Args:
            db (Connection): The database connection object.
            request_id (int): The ID of the request made. 
            doi (str): ID of the literature entry to be updated.
            inputinfo (InputLiteratureDetails): The literature data to be added.
            authors (List[AuthorDetails]): Authors related.
        """
 
    def update_authors(self, db: Connection,
                          request_id: str,
                          author_id: int,
                          user_info: UserInformation,
                          inputinfo: AuthorDetails
                          ) -> ResponseModel[LiteratureResponse]:
        """
        Validates input and updates a author entry in the database.

        Args:
            db (Connection): The database connection object.
            request_id (int): The ID of the request made. 
            author_id (int): ID of the author entry to be updated.
            inputinfo (AuthorDetails): The author data to be changed.
        """

    def get_work(self, db: Connection, request_id: str, doi: str) -> ResponseModel[WorkResponse]:
        """
        Retrieves a specific literature entry from the database.
        
        Args:
            db (Connection): The database connection object.
            request_id (int): The ID of the request made. 
            doi (str): doi (digital object identifier) is given to most written media. Serving as p-key.
        """

      
    def delete_literature(self, db: Connection, request_id: str, doi: str) -> ResponseModel:
        """
        Validates input and deletes a specific literature entry from the database.
        
        Args:
            db (Connection): The database connection object.
            request_id (int): The ID of the request made. 
            doi (str): doi (digital object identifier) is given to most written media. Serving as p-key.
        """

    def list_all_project_literature(self, db: Connection, request_id: str, research_project_id: int, skip: int = 0, limit: int = 15) -> ResponseModel[List[WorkResponse]]:
        """
        Lists all literature entries associated with a given research project.

        Args:
            db (Connection): The database connection object.
            request_id (int): The ID of the request made. 
            research_project_id (int): relevant project.
        
        """
    
    def list_deliverable_literature(self, db: Connection, request_id: str, deliverable_id: int, skip: int = 0, limit: int = 15) ->ResponseModel[List[WorkResponse]]:
        """
        Lists all literature entries associated with a given deliverable.
        
        Args:
            db (Connection): The database connection object.
            request_id (int): The ID of the request made. 
            deliverable_id (int): relevant deliverable.
        
        """

    def search_all_literature_by_author(self, db: Connection, request_id: str, author_id: int, skip: int = 0, limit: int = 15) -> ResponseModel[List[WorkResponse]]:
        """
        Searches for literature entries (database-wide) based on author.
        
        Args:
            db (Connection): The database connection object.
            request_id (int): The ID of the request made. 
            author_id (int): relevant author.
                
        """

    def delete_author(self, db: Connection, request_id: str, author_id: int) -> ResponseModel:
        """
        Deletes a specific author entry from the database.
        
        Args:
            db (Connection): The database connection object.
            request_id (int): The ID of the request made. 
            author_id (int): relevant author.
        """

    def find_author(self, db: Connection, request_id: str, fn: Optional[str], ln: Optional[str], skip: int = 0, limit: int = 15) -> ResponseModel[List[AuthorResponse]]:
        """
        Find author by name.

        Args:
            db (Connection): The database connection object.
            request_id (int): The ID of the request made. 
            fn (Optional[str]): relevant author first name, middle name or initial, and or suffix.
            ln (Optional[str]): relevant author last name(s).
        """                                   

    def new_attribution(self, db: Connection, request_id: str, doi: str, author: int) -> ResponseModel:
        """
        Add new attribution.
        
        Args:
            db (Connection): The database connection object.
            request_id (int): The ID of the request made. 
            doi (str): relevant literature.
            author (int): relevant author.
        """    

    def remove_attribution(self, db: Connection, request_id: str, doi: str, author: int) -> ResponseModel:
        """
        Remove an attribution.
        
        Args:
            db (Connection): The database connection object.
            request_id (int): The ID of the request made. 
            doi (str): relevant literature.
            author (int): relevant author.
        """  
        