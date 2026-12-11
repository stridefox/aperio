# features/research/services.py
# Business logic for the 'research' feature. Called by the router.
from fastapi import status
from pymysql.connections import Connection
from features.research.interfaces import ResearchInterface
from core.exceptions import APIException
from core.response_model import ResponseModel, APIResponse
from core.logging import Logger
from database.query_executor import QueryExecutor
from features.research.query import ResearchQuery
from features.research.exceptions import NotFound, InvalidInput
from features.research.schema.input import ResearchProject, UserToProject
from features.research.schema.response import ResearchActResponse
from features.users.schema.response import UserResponse
from typing import List

class ResearchService(ResearchInterface):
    queryagent = QueryExecutor()
    res_query = ResearchQuery()
    res_service_logger = Logger("res_service_logger").initialize_logger()

    
    @property
    def purpose(self) -> str:
        return "Manages overarching research projects."
    
    def create_research_project(self, db: Connection, request_id: str, project: ResearchProject) -> ResponseModel:
        """
        Creates a new research project in the database.

        Args:
            db (Connection): The database connection object.
            request_id (str): ID of the request. 
            project (ResearchProject): Project data
        """
        self.res_service_logger.info("Calling for creation of project [{}]".format(request_id))

        query = self.queryagent.execute_query(
                    db_connection  = db,
                    query = self.res_query.CREATE_PROJ,
                    params = (project.started_on,
                    project.expected_end_time ,
                    project.actual_end_time,
                    project.is_tentative,
                    project.started_by,
                    project.project_title,
                    project.description,)
                    )
        # Get new version
        query = self.queryagent.execute_query(
            db_connection = db,
            query = self.res_query.GET_LATEST
            )
        if query:
            self.res_service_logger.info("Create /research/add [{}] - Project created successfully".format(request_id))
            return ResponseModel(
                        server_status_code = status.HTTP_200_OK,
                        request_id = request_id,
                        api_data = APIResponse(
                            api_status_code = 20000,
                            api_status_message = "Project created successfully", 
                            data = None
                        )
                    ).to_json_response()
        else:
            raise APIException        

    def update_research_project(self, db: Connection, request_id: str, project_id: int, project: ResearchProject) -> ResponseModel:
        """
        Updates an existing research project in the database.

        Args:
            db (Connection): The database connection object.
            request_id (str): ID of the request. 
            project_id (int): Specific project to update.
            project (ResearchProject): Project data 
        """
        self.res_service_logger.info("Calling for update of project [{}]".format(request_id))
        query = self.queryagent.execute_query(
            db_connection = db,
            query = self.res_query.GET_PROJ,
            params = (project_id,)
            )

        if not query:
            raise NotFound()


        query = self.queryagent.execute_query(
                    db_connection  = db,
                    query = self.res_query.UPDATE_PROJ,
                    params = (project.started_on,
                    project.expected_end_time ,
                    project.actual_end_time,
                    project.is_tentative,
                    project.started_by,
                    project.project_title,
                    project.description,)
                    )
        # Get new version
        query = self.queryagent.execute_query(
            db_connection = db,
            query = self.res_query.GET_PROJ,
            params = (project_id,)
            )
        if query:
            self.res_service_logger.info("Update /research/update [{}] - Project updated successfully".format(request_id))
            return ResponseModel(
                        server_status_code = status.HTTP_200_OK,
                        request_id = request_id,
                        api_data = APIResponse(
                            api_status_code = 20000,
                            api_status_message = "Project update successfully", 
                            data = None
                        )
                    ).to_json_response()
        else:
            raise APIException        

    def get_research_project(self, db: Connection, request_id: str, project_id: int) -> ResponseModel[ResearchActResponse]:
        """
        Retrieves research project details from the database based on provided project_id.

        Args:
            db (Connection): The database connection object.
            request_id (str): ID of the request. 
            project_id (int): Specific project to update.
        """
        self.res_service_logger.info("Calling for fetch of project [{}]".format(request_id))
        query = self.queryagent.execute_query(
                    db_connection = db,
                    query = self.res_query.GET_PROJ,
                    params = (project_id,)
                    )
        if query:
            self.res_service_logger.info("Read /research/read [{}] - Project fetched successfully".format(request_id))
            return ResponseModel(
                        server_status_code = status.HTTP_200_OK,
                        request_id = request_id,
                        api_data = APIResponse(
                            api_status_code = 20000,
                            api_status_message = "Project fetch successful", 
                            data = ResearchActResponse(**query)
                        )
                    ).to_json_response()
        else:
            raise APIException()   

    def delete_research_project(self, db: Connection, request_id: str, project_id: int) -> ResponseModel:    
        """
        Deletes a research project from the database based on provided project_id.

        Args:
            db (Connection): The database connection object.
            request_id (str): ID of the request. 
            project_id (int): The unique identifier of the research project to delete.
        """
        self.res_service_logger.info("Calling for delete of project [{}]".format(request_id))
        
        query = self.queryagent.execute_query(
            db_connection = db,
            query = self.res_query.GET_PROJ,
            params = (project_id,)
            )

        if not query:
            raise NotFound("Project doesn't exist.")

        query = self.queryagent.execute_query(
            db_connection  = db,
            query = self.res_query.DEL_PROJ,
            params = ())
        
        self.res_service_logger.info("Delete /research/delete [{}] - Project removed successfully".format(request_id))
        
        return ResponseModel(
                    server_status_code = status.HTTP_200_OK,
                    request_id = request_id,
                    api_data = APIResponse(
                        api_status_code = 20000,
                        api_status_message = "Project delete successful", 
                        data = None
                    )
                ).to_json_response()


    def assign_user(self, db: Connection, request_id: str, map: UserToProject) -> ResponseModel:
        """
        Assign a project to a user.

        Args:
            db (Connection): The database connection object.
            request_id (str): THe specific request id.
            map (UserToProject): mapping details.
        """
        self.res_service_logger.info("Calling for assignment of user to project [{}]".format(request_id))

        # check user exists
        query = self.queryagent.execute_query(
            db_connection = db,
            query = self.res_query.USER_EXIST,
            params = (map.user_id,)
            )

        if not query:
            raise NotFound("User doesn't exist.") 

        # check project exists
        query = self.queryagent.execute_query(
            db_connection = db,
            query = self.res_query.GET_PROJ,
            params = (map.project_id,)
            )

        if not query:
            raise NotFound("Project doesn't exist.") 

        # check if assignment already exists

        query = self.queryagent.execute_query(
            db_connection = db,
            query = self.res_query.ASSIGNMENT_EXISTS,
            params = (map.user_id, map.project_id,)
            )

        if query:
            raise InvalidInput("Assignment already exists.") 

        query = self.queryagent.execute_query(
                    db_connection = db,
                    query = self.res_query.CREATE_USER_ASSIGNMENT,
                    params = (map.project_id, map.user_id,)
                    )
        self.res_service_logger.info("Update /research/update [{}] - Project assigned successfully".format(request_id))
        return ResponseModel(
                    server_status_code = status.HTTP_200_OK,
                    request_id = request_id,
                    api_data = APIResponse(
                        api_status_code = 20000,
                        api_status_message = "Project assigned successfully", 
                        data = None
                    )
                ).to_json_response()

        

    def deassign_user(self, db: Connection, request_id: str, map: UserToProject) -> ResponseModel:
        """
        Remove the assignment of a project from a user.
        
        Args:
            db (Connection): The database connection object.
            request_id (str): THe specific request id.
            map (UserToProject): mapping details.
        """
        self.res_service_logger.info("Calling for removal of user from project [{}]".format(request_id))

        # check if assignment exists

        query = self.queryagent.execute_query(
            db_connection = db,
            query = self.res_query.ASSIGNMENT_EXISTS,
            params = (map.user_id, map.project_id,)
            )

        if not query:
            raise NotFound("Assignment does not exist.") 

        query = self.queryagent.execute_query(
                    db_connection = db,
                    query = self.res_query.DELETE_USER_ASSIGNMENT,
                    params = (map.project_id, map.user_id,)
                    )

        self.res_service_logger.info("Update /research/update [{}] - User removed successfully".format(request_id))
        return ResponseModel(
                    server_status_code = status.HTTP_200_OK,
                    request_id = request_id,
                    api_data = APIResponse(
                        api_status_code = 20000,
                        api_status_message = "User removed successfully", 
                        data = None
                    )
                ).to_json_response()        

    def list_user(self, db: Connection, project_id: int, request_id: str, skip: int = 0, limit: int = 15) -> ResponseModel[List[UserResponse]]:
        """
        List team of a project.

        Args:
            db (Connection): The database connection object.
            request_id (str): The specific request id.
            project_id (int): research id
        """
        self.res_service_logger.info("Calling for fetch of users associated with project [{}]".format(request_id))
                        
        # check project exists
        query = self.queryagent.execute_query(
            db_connection = db,
            query = self.res_query.GET_PROJ,
            params = (map.project_id, skip, limit,)
            )

        if not query:
            raise NotFound("Project doesn't exist.") 

        query = self.queryagent.execute_query(
            db_connection = db,
            query = self.res_query.SHOW_ASSIGNED_USERS,
            params = (project_id, ),
            return_single=False
            )


        self.res_service_logger.info("Team fetched successfully [{}]".format(request_id))
        return ResponseModel(
            server_status_code = status.HTTP_200_OK,
            request_id = request_id,
            api_data = APIResponse(
                api_status_code = 20000,
                api_status_message = "Fetch successful",
                data = [UserResponse(**q) for q in (query or [])]
            )      
        ).to_json_response()  



    






