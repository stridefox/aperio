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
from features.research.schema.input import BaseResearchProject, CreateResearchProject, UpdateResearchProject, RESEARCHPROJ_COLTYPES, DeleteResearchProject
from features.research.schema.response import ResearchActResponse
from typing import Any
from datetime import datetime

class ResearchService(ResearchInterface):
    queryagent = QueryExecutor()
    res_query = ResearchQuery()
    res_service_logger = Logger("res_service_logger").initialize_logger()

    
    @property
    def purpose(self) -> str:
        return "Manages overarching research projects."
    def _confirm_existence_and_retrieve(self, project_id: int, request_id: str, db: Connection):
                query = self.queryagent.execute_query(
                db_connection = db,
                query = self.res_query.GETPROJ,
                params=(project_id,)
                )

                if query:
                    return True
                else:
                    raise NotFound
    def create_research_project(self, db: Connection, request_id: str, started_on: datetime | None, expected_end_time: datetime, actual_end_time: datetime | None, is_tentative: bool | None, started_by: int, project_title: str, description: str | None,) -> ResponseModel[ResearchActResponse]:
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
        self.res_service_logger.info("Calling for creation of project [{}]".format(request_id, project_title))

        query = self.queryagent.execute_query(
            db_connection  = db,
            query = self.res_query.CREATEPROJ,
            params = (started_on,
            expected_end_time ,
            actual_end_time,
            is_tentative,
            started_by,
            project_title,
            description,)
            )

        # Get new version
        query = self.queryagent.execute_query(
            db_connection = db,
            query = self.res_query.GETLATEST
            )
        if query:
            self.res_service_logger.info("Create /research/add [{}] - Project created successfully for Project: {}".format(request_id , project_title))
            return ResponseModel(
                        server_status_code = status.HTTP_200_OK,
                        request_id = request_id,
                        api_data = APIResponse(
                            api_status_code = 20000,
                            api_status_message = "Project created successfully", 
                            data = ResearchActResponse(**query)
                        )
                    ).to_json_response()
        else:
            raise APIException
        
    def update_research_project(self, db: Connection,  request_id: str, project_id: int, column_name: str, new_value: Any) -> ResponseModel[ResearchActResponse]:
        """
        Updates an existing research project in the database.

        Args:
            db (Connection): The database connection object.
            project_id (int): The unique identifier of the research project to update.
            column_name (str): Column to change
            new_value (Any): New value     
        """
        self.res_service_logger.info("Calling for update of project [{}]".format(request_id, project_id))

        if column_name not in RESEARCHPROJ_COLTYPES:
            raise InvalidInput("Column of that name not found")
        
        self._confirm_existence_and_retrieve(self, project_id=project_id,request_id=request_id, db=db)
        interim_query = self.res_query.UPDATEPROJ.format(column_name = column_name)
        query = self.queryagent.execute_query(
            db_connection  = db,
            query = interim_query,
            params = (new_value, project_id,)
            )

        # Get new version
        query = self.queryagent.execute_query(
            db_connection  = db,
            query = self.res_query.GETPROJ,
            params = (project_id,)
            )
        if query:
            self.res_service_logger.info("PUT /research/update [{}] - Project updated successfully for Project: {}".format(request_id , project_id))
            return ResponseModel(
                        server_status_code = status.HTTP_200_OK,
                        request_id = request_id,
                        api_data = APIResponse(
                            api_status_code = 20000,
                            api_status_message = "Project updated successfully", 
                            data = ResearchActResponse(**query)
                        )
                    ).to_json_response()
        else:
            raise APIException

        
    def get_research_project(self, db: Connection, request_id: str, project_id: int) -> ResponseModel[ResearchActResponse]:
        """
        Retrieves research project details from the database based on provided project_id.

        Args:
            db (Connection): The database connection object.
            project_id (int): The unique identifier of the research project to retrieve.
        """
        self.res_service_logger.info("Calling for read of project [{}]".format(request_id, project_id))
                
        query = self._confirm_existence_and_retrieve
    
        if query:
            self.res_service_logger.info("GET /research/retrieve [{}] - Project retrieved successfully for Project: {}".format(request_id, project_id))
            return ResponseModel(
                        server_status_code = status.HTTP_200_OK,
                        request_id = request_id,
                        api_data = APIResponse(
                            api_status_code = 20000,
                            api_status_message = "Project read successfully", 
                            data = ResearchActResponse(**query)
                        )
                    ).to_json_response()
        else:
             raise NotFound

    def delete_research_project(self, db: Connection,  request_id: str, project_id: int) -> ResponseModel:    
        """
        Deletes a research project from the database based on provided project_id.

        Args:
            db (Connection): The database connection object.
            project_id (int): The unique identifier of the research project to delete.
        """
        self.res_service_logger.info("Calling for delete of project [{}]".format(request_id, project_id))
        self._confirm_existence_and_retrieve(self, project_id=project_id,request_id=request_id, db=db)
        query = self.queryagent.execute_query(
            db_connection =db,
            query = self.res_query.DELPROJ,
            params = (project_id,)
        )

        self.res_service_logger.info("DELETE /research/remove [{}] - Project removed successfully for Project: {}".format(request_id, project_id))
        return ResponseModel(
                        server_status_code = status.HTTP_200_OK,
                        request_id = request_id,
                        api_data = APIResponse(
                            api_status_code = 20000,
                            api_status_message = "Project removed successfully", 
                        )
                    ).to_json_response()
                







