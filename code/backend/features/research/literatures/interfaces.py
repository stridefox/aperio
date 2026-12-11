# features/research/literatures/interfaces.py
# Interfaces / abstract base classes for the 'research/literatures' feature.



from pymysql.connections import Connection
from typing import Protocol, runtime_checkable, List
from features.auth.schema.input import UserInformation
from core.response_model import ResponseModel
from features.research.literatures.schema.input import InputLiteratureDetails, AuthorDetails
from features.research.literatures.schema.response import LiteratureResponse, AuthorResponse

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
                          user_info: UserInformation,
                          inputinfo: InputLiteratureDetails
                          ) -> ResponseModel[LiteratureResponse]:
        """
        Creates a new literature entry in the database.

        Args:
            db (Connection): The database connection object.
            request_id (str): DOI of the literature entry. Serves as primary key.
            user_info (UserInformation): The logged-in user creating the deliverable.
            inputinfo (InputLiteratureDetails): The literature input details.
        """

    def update_literature(self, db: Connection,
                          request_id: str,
                          doi: str,
                          user_info: UserInformation,
                          inputinfo: InputLiteratureDetails
                          ) -> ResponseModel[LiteratureResponse]:
        """
        Validates input and updates a deliverable entry in the database.

        Args:
            db (Connection): The database connection object.
            request_id (int): The ID of the request made. 
            doi (str): ID of the literature entry to be updated.
            deliverable_data (DeliverableInput): The deliverable data to be added.
            user_info (UserInformation): The logged-in user creating the deliverable.
            request_id (str): ID of the request made.
        """
 
    def update_authors(self, db: Connection,
                          request_id: str,
                          author_id: int,
                          user_info: UserInformation,
                          inputinfo: AuthorDetails
                          ) -> ResponseModel[LiteratureResponse]:
        """
        Validates input and updates a deliverable entry in the database.

        Args:
            db (Connection): The database connection object.
            request_id (int): The ID of the request made. 
            author_id (int): ID of the author entry to be updated.
            deliverable_data (DeliverableInput): The deliverable data to be added.
            user_info (UserInformation): The logged-in user creating the deliverable.
            request_id (str): ID of the request made.
        """

    def get_literature(self, db: Connection, user_info: UserInformation, request_id: str, doi: str) -> ResponseModel[LiteratureResponse]:
        """
        Retrieves a specific literature entry from the database.
        
        Args:
            db (Connection): The database connection object.
            request_id (int): The ID of the request made. 
            user_info (UserInformation): The logged-in user creating the deliverable.
            doi (str): doi (digital object identifier) is given to most written media. Serving as p-key.
        """

      
    def delete_literature(self, db: Connection, user_info: UserInformation, request_id: str, doi: str) -> ResponseModel:
        """
        Validates input and deletes a specific literature entry from the database.
        
        Args:
            db (Connection): The database connection object.
            request_id (int): The ID of the request made. 
            user_info (UserInformation): The logged-in user creating the deliverable.
            doi (str): doi (digital object identifier) is given to most written media. Serving as p-key.
        """

    def list_all_literature(self, db: Connection, user_info: UserInformation, request_id: str, research_project_id: int) -> ResponseModel[List[LiteratureResponse]]:
        """
        Lists all literature entries associated with a given research project.

        Args:
            db (Connection): The database connection object.
            request_id (int): The ID of the request made. 
            user_info (UserInformation): The logged-in user creating the deliverable.
            research_project_id (int): relevant project.
        
        """
    
    def list_deliverable_literature(self, db: Connection, user_info: UserInformation, request_id: str, deliverable_id: int) ->ResponseModel[List[LiteratureResponse]]:
        """
        Lists all literature entries associated with a given deliverable.
        
        Args:
            db (Connection): The database connection object.
            request_id (int): The ID of the request made. 
            user_info (UserInformation): The logged-in user creating the deliverable.
            deliverable_id (int): relevant deliverable.
        
        """

    def search_all_literature_by_author(self, db: Connection, user_info: UserInformation, request_id: str, author_id: int) -> ResponseModel[List[LiteratureResponse]]:
        """
        Searches for literature entries (database-wide) based on author.
        
        Args:
            db (Connection): The database connection object.
            request_id (int): The ID of the request made. 
            user_info (UserInformation): The logged-in user creating the deliverable.
            author_id (int): relevant author.
                
        """

    def delete_author(self, db: Connection, user_info: UserInformation, request_id: str, author_id: int) -> ResponseModel:
        """
        Deletes a specific author entry from the database.
        
        Args:
            db (Connection): The database connection object.
            request_id (int): The ID of the request made. 
            user_info (UserInformation): The logged-in user creating the deliverable.
            author_id (int): relevant author.
        """

    def find_author(self, db: Connection, user_info: UserInformation, request_id: str, fn: str, ln: str) -> ResponseModel[List[AuthorResponse]]:
        """
        Find author by name.

        Args:
            db (Connection): The database connection object.
            request_id (int): The ID of the request made. 
            user_info (UserInformation): The logged-in user creating the deliverable..
            fn (str): relevant author.
            ln (str): relevant author.
        """                                   