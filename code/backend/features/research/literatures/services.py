"""
features/research/literatures/services.py
# Business logic for the 'research/literatures' feature. Called by the router.
"""

# Importing the necessary modules
from fastapi import status
from pymysql.connections import Connection
from typing import List, Optional
# Importing from local modules
from core.response_model import ResponseModel, APIResponse
from core.logging import Logger
from database.query_executor import QueryExecutor
from features.research.deliverables.query import LiteratureQuery
from features.research.exceptions import NotFound
from features.research.literatures.schema.input import InputLiteratureDetails, AuthorDetails
from features.research.literatures.schema.response import LiteratureResponse, AuthorResponse, WorkResponse
from features.research.literatures.interfaces import LiteratureInterface
#from features.research.literatures.exceptions import

class LiteratureServices(LiteratureInterface):
    queryagent = QueryExecutor()
    literature_query = LiteratureQuery()
    res_service_logger = Logger("res_service_logger").initialize_logger()
        
    @property
    def purpose(self) -> str:
        return "Manage requests related to literature and its authors."

    def create_literature(self, db: Connection,
                          request_id: str,
                          inputinfo: InputLiteratureDetails,
                          authors: List[AuthorDetails],
                          ) -> ResponseModel[LiteratureResponse]:
        """
        Creates a new literature entry in the database.

        Args:
            db (Connection): The database connection object.
            request_id (str): DOI of the literature entry. Serves as primary key.
            inputinfo (InputLiteratureDetails): The literature input details.
        """
        self.res_service_logger.info("Adding a new literature entry [{}]".format(request_id))

        self.queryagent.execute_query(
            db_connection = db,
            query = self.literature_query.CREATELITENTRY,
            params = (
                inputinfo.doi,
                inputinfo.title,
                inputinfo.source,
                inputinfo.deliverable_id,
            )
        )

        # get lit id
        new_id = self.queryagent.execute_query(
                            db_connection = db,
                            query = self.literature_query.GETLATESTID
        ).fetchone()
        
        # handle attributions
        for author in authors:
            self.queryagent.execute_query(
                    db_connection = db,
                    query = "CALL handle_attribution(%s, %s, %s, %s);",
                    params = (new_id, author.author_first, author.author_last, author.profession)) 

    def update_literature(self, db: Connection,
                          request_id: str,
                          doi: str,
                          inputinfo: InputLiteratureDetails
                          ) -> ResponseModel[LiteratureResponse]:
        """
        Validates input and updates a literature entry in the database.

        Args:
            db (Connection): The database connection object.
            request_id (int): The ID of the request made. 
            doi (str): ID of the literature entry to be updated.
            inputinfo (InputLiteratureDetails): The literature data to be added.
          
        """
        self.res_service_logger.info("Updating a new literature entry [{}]".format(request_id))
        
        # check that literature entry exists
        query = self.queryagent.execute_query(
                    db_connection = db,
                    query = self.literature_query.GETLITENTRY,
                    params = (doi,)
        )
        if not query:
            raise NotFound("Literature entry not found.")   
        else:
            # call query
            self.queryagent.execute_query(
                    db_connection = db,
                    query = self.literature_query.EDITLITENTRY,
                    params = (inputinfo.doi,
                        inputinfo.title,
                        inputinfo.source,
                        inputinfo.deliverable_id,)         
            ) 

            # Query to get the updated data
            updated = self.queryagent.execute_query(
                db_connection = db,
                query = self.literature_query.GETLITENTRY,
                params = (doi,)         
                ) 

            self.res_service_logger.info("Literature entry updated successfully [{}]".format(request_id))
            return ResponseModel(
                server_status_code = status.HTTP_200_OK,
                request_id = request_id,
                api_data = APIResponse(
                    api_status_code = 20000,
                    api_status_message = "Literature entry updated successfully",
                    data = LiteratureResponse(**updated)
                )
            ).to_json_response()      
            
 
    def update_authors(self, db: Connection,
                          request_id: str,
                          author_id: int,
                          inputinfo: AuthorDetails
                          ) -> ResponseModel[LiteratureResponse]:
        """
        Validates input and updates a author entry in the database.

        Args:
            db (Connection): The database connection object.
            request_id (int): The ID of the request made. 
            author_id (int): ID of the author entry to be updated.
            inputinfo (AuthorDetails): The author data to be added.
           
        """
        self.res_service_logger.info("Updating an author entry [{}]".format(request_id))
        
        # check that author entry exists
        query = self.queryagent.execute_query(
                            db_connection = db,
                            query = self.literature_query.AUTHOREXISTS,
                            params = (author_id,)
                )
        if not query:
               raise NotFound("Author entry not found.")   
        else:
            # call query
            self.queryagent.execute_query(
                db_connection = db,
                query = self.literature_query.EDITAUTHORENTRY,
                params = (inputinfo.first_name,
                        inputinfo.last_name,
                        inputinfo.profession,
                        inputinfo.active_since,
                        inputinfo.reference,)         
            )

            # Query to get the updated data
            updated = self.queryagent.execute_query(
                db_connection = db,
                query = self.literature_query.AUTHOREXISTS,
                params = (author_id,)         
                ) 

            self.res_service_logger.info("Author updated successfully [{}]".format(request_id))
            return ResponseModel(
                server_status_code = status.HTTP_200_OK,
                request_id = request_id,
                api_data = APIResponse(
                    api_status_code = 20000,
                    api_status_message = "Author entry updated successfully",
                    data = LiteratureResponse(**updated)
                )
            ).to_json_response()              


    def get_work(self, db: Connection, request_id: str, doi: str) -> ResponseModel[WorkResponse]:
        """
        Retrieves a specific literature entry work info from the database.
        
        Args:
            db (Connection): The database connection object.
            request_id (int): The ID of the request made. 
            doi (str): doi (digital object identifier) is given to most written media. Serving as p-key.
        """
        self.res_service_logger.info("Fetching work details [{}]".format(request_id))

        query = self.queryagent.execute_query(
            db_connection = db,
            query = self.literature_query.GETWORKINFO,
            params = (doi,)         
            ) 

        self.res_service_logger.info("Fetch successful [{}]".format(request_id))
        return ResponseModel(
            server_status_code = status.HTTP_200_OK,
            request_id = request_id,
            api_data = APIResponse(
                api_status_code = 20000,
                api_status_message = "Fetch successful",
                data = WorkResponse(**query)
            )
        ).to_json_response()           

      
    def delete_literature(self, db: Connection, request_id: str, doi: str) -> ResponseModel:
        """
        Validates input and deletes a specific literature entry from the database.
        
        Args:
            db (Connection): The database connection object.
            request_id (int): The ID of the request made. 
            doi (str): doi (digital object identifier) is given to most written media. Serving as p-key.
        """
        self.res_service_logger.info("Deleting a literature entry [{}]".format(request_id))

         # check that literature entry exists
        query = self.queryagent.execute_query(
                    db_connection = db,
                    query = self.literature_query.GETLITENTRY,
                    params = (doi,)
        )
        if not query:
            raise NotFound("Literature entry not found.") 

        self.queryagent.execute_query(
            db_connection = db,
            query = self.literature_query.DELETELITENTRY,
            params = (doi,)
        ) 
        self.res_service_logger.info("Deletion successful [{}]".format(request_id))
        return ResponseModel(
            server_status_code = status.HTTP_200_OK,
            request_id = request_id,
            api_data = APIResponse(
                api_status_code = 20000,
                api_status_message = "Deletion successful",
                data = LiteratureResponse(**query)
            )
        ).to_json_response() 

    def delete_author(self, db: Connection, request_id: str, author_id: int) -> ResponseModel:
        """
        Deletes a specific author entry from the database.
        
        Args:
            db (Connection): The database connection object.
            request_id (int): The ID of the request made. 
            author_id (int): relevant author.
        """
        self.res_service_logger.info("Deleting author entry [{}]".format(request_id))
                
        # check that author entry exists
        query = self.queryagent.execute_query(
                            db_connection = db,
                            query = self.literature_query.AUTHOREXISTS,
                            params = (author_id,)
                )
        if not query:
                raise NotFound("Author entry not found.")  

        # delete call
        self.queryagent.execute_query(
            db_connection = db,
            query = self.literature_query.DELETEAUTHORENTRY,
            params = (author_id,)
        )
        self.res_service_logger.info("Deletion successful [{}]".format(request_id))
        return ResponseModel(
            server_status_code = status.HTTP_200_OK,
            request_id = request_id,
            api_data = APIResponse(
                api_status_code = 20000,
                api_status_message = "Deletion successful",
                data = AuthorResponse(**query)
            )
        ).to_json_response()



    def list_all_project_literature(self, db: Connection, request_id: str, research_project_id: int, skip: int = 0, limit: int = 15) -> ResponseModel[List[WorkResponse]]:
        """
        Lists all literature entries work info associated with a given research project.

        Args:
            db (Connection): The database connection object.
            request_id (int): The ID of the request made. 
            research_project_id (int): relevant project.
        """
        self.res_service_logger.info("Fetching literature entries by project [{}]".format(request_id))
        query = self.queryagent.execute_query(
                    db_connection = db,
                    query = self.literature_query.GETWORKINFOBYPROJ,
                    params = (research_project_id, limit, skip),
                    return_single = False         
                    ) 
        
        self.res_service_logger.info("Fetch successful [{}]".format(request_id))
        return ResponseModel(
            server_status_code = status.HTTP_200_OK,
            request_id = request_id,
            api_data = APIResponse(
                api_status_code = 20000,
                api_status_message = "Fetch successful",
                data = [WorkResponse(**q) for q in (query or [])]
            )
        ).to_json_response()           
        
    
    def list_deliverable_literature(self, db: Connection, request_id: str, deliverable_id: int, skip: int = 0, limit: int = 15) ->ResponseModel[List[LiteratureResponse]]:
        """
        Lists all literature entries associated with a given deliverable.
        
        Args:
            db (Connection): The database connection object.
            request_id (int): The ID of the request made. 
            deliverable_id (int): relevant deliverable.
        """
        self.res_service_logger.info("Fetching literature entries by deliverable [{}]".format(request_id))
        query = self.queryagent.execute_query(
                    db_connection = db,
                    query = self.literature_query.GETWORKINFOBYDELIVERABLE,
                    params = (deliverable_id, limit, skip),
                    return_single = False         
                    ) 
        
        self.res_service_logger.info("Literature entry updated successfully [{}]".format(request_id))
        return ResponseModel(
            server_status_code = status.HTTP_200_OK,
            request_id = request_id,
            api_data = APIResponse(
                api_status_code = 20000,
                api_status_message = "Fetch successful",
                data = [WorkResponse(**q) for q in (query or [])]
            )      
        ).to_json_response()   
    
    def search_all_literature_by_author(self, db: Connection, request_id: str, fn: str, ln: str, skip: int = 0, limit: int = 15) -> ResponseModel[List[LiteratureResponse]]:
        """
        Searches for literature entries (database-wide) based on author.
        
        Args:
            db (Connection): The database connection object.
            request_id (int): The ID of the request made. 
            fn (str): relevant author first name.  
            ln (str): relevant author last name.            
        """
        self.res_service_logger.info("Fetching literature entries by author [{}]".format(request_id))
        query = self.queryagent.execute_query(
                    db_connection = db,
                    query = self.literature_query.GETWORKINFOBYAUTHOR,
                    params = (ln, fn, limit, skip),
                    return_single = False         
                    ) 
        
        self.res_service_logger.info("Fetch successful [{}]".format(request_id))
        return ResponseModel(
            server_status_code = status.HTTP_200_OK,
            request_id = request_id,
            api_data = APIResponse(
                api_status_code = 20000,
                api_status_message = "Fetch successful",
                data = [WorkResponse(**q) for q in (query or [])]
            )
        ).to_json_response()                   




    def find_author(self, db: Connection, request_id: str, fn: Optional[str], ln: Optional[str], skip: int = 0, limit: int = 15) -> ResponseModel[List[AuthorResponse]]:
        """
        Find author by name.

        Args:
            db (Connection): The database connection object.
            request_id (int): The ID of the request made. 
            fn (Optional[str]): relevant author first name, middle name or initial, and or suffix.
            ln (Optional[str]): relevant author last name(s).
        """  
        self.res_service_logger.info("Finding author entries by name [{}]".format(request_id))
        if fn :
            if ln:
                  fluidquery = self.literature_query.AUTHOR_BY_FULLNAME
            else:
                 fluidquery = self.literature_query.AUTHOR_BY_FIRSTNAME
        else:
            if ln:
                fluidquery = self.literature_query.AUTHOR_BY_LASTNAME
            else:
                raise ValueError("At least one name entry must be non-null.")
             
        
        query = self.queryagent.execute_query(
                    db_connection = db,
                    query = fluidquery,
                    params = (fn, ln, limit, skip),
                    return_single = False         
                    ) 
        
        self.res_service_logger.info("Fetch successful [{}]".format(request_id))
        return ResponseModel(
            server_status_code = status.HTTP_200_OK,
            request_id = request_id,
            api_data = APIResponse(
                api_status_code = 20000,
                api_status_message = "Fetch successful",
                data = [AuthorResponse(**q) for q in (query or [])]
            )
        ).to_json_response() 

    def new_attribution(self, db: Connection, request_id: str, doi: str, author: int) -> ResponseModel:
        """
        Add new attribution
        
        Args:
            db (Connection): The database connection object.
            request_id (int): The ID of the request made. 
            doi (str): relevant literature.
            author (int): relevant author.
        """ 
        self.res_service_logger.info("Adding attribution [{}]".format(request_id))
       
        # check that literature entry exists
        query = self.queryagent.execute_query(
                    db_connection = db,
                    query = self.literature_query.GETLITENTRY,
                    params = (doi,)
        )
        if not query:
            raise NotFound("Literature entry not found.")  

        # check that author entry exists
        query = self.queryagent.execute_query(
                            db_connection = db,
                            query = self.literature_query.AUTHOREXISTS,
                            params = (author,)
                )
        if not query:
                raise NotFound("Author entry not found.")  

        # check attributions
        query = self.queryagent.execute_query(
                                    db_connection = db,
                                    query = self.literature_query.ATTRIBUTIONEXISTS2,
                                    params = (author,)
                        )
        if query:
                raise ValueError("Attribution already exists.")
        else:
            self.queryagent.execute_query(
                                db_connection = db,
                                query = self.literature_query.ADDATTRIBUTION,
                                params = (author, doi, )
            )
            self.res_service_logger.info("Create attribution success [{}]".format(request_id))
            return ResponseModel(
                server_status_code = status.HTTP_200_OK,
                request_id = request_id,
                api_data = APIResponse(
                    api_status_code = 20000,
                    api_status_message = "Add attribution successful",
                    data = None
                )
            ).to_json_response()  

               
    

    def remove_attribution(self, db: Connection, request_id: str, doi: str, author: int) -> ResponseModel:
        """
        Remove an attribution
        
        Args:
            db (Connection): The database connection object.
            request_id (int): The ID of the request made. 
            doi (str): relevant literature.
            author (int): relevant author.
        """
        query = self.queryagent.execute_query(
                                            db_connection = db,
                                            query = self.literature_query.ATTRIBUTIONEXISTS2,
                                            params = (author,)
                                )
        if not query:
                raise ValueError("Attribution already exists.")
        else:
            self.queryagent.execute_query(
                                db_connection = db,
                                query = self.literature_query.REMOVEATTRIBUTION,
                                params = (author, doi, )
            )
            self.res_service_logger.info("Remove attribution success [{}]".format(request_id))
            return ResponseModel(
                server_status_code = status.HTTP_200_OK,
                request_id = request_id,
                api_data = APIResponse(
                    api_status_code = 20000,
                    api_status_message = "Remove attribution successful",
                    data = None
                )
            ).to_json_response()  
            

       