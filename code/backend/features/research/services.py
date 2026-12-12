# features/research/services.py
# Business logic for the 'research' feature. Called by the router.
from datetime import datetime
from typing import Any, Optional

from fastapi import status
from pymysql.connections import Connection

from core.exceptions import APIException
from core.logging import Logger
from core.response_model import ResponseModel, APIResponse
from database.query_executor import QueryExecutor
from features.research.exceptions import NotFound, InvalidInput, AlreadyAssigned
from features.research.interfaces import ResearchInterface
from features.research.query import ResearchQuery
from features.research.schema.input import RESEARCHPROJ_COLTYPES
from features.research.schema.response import ResearchActResponse, ProjectPPL
from features.users.schema.response import UserResponse


class ResearchService(ResearchInterface):
    queryagent = QueryExecutor()
    res_query = ResearchQuery()
    res_service_logger = Logger("res_service_logger").initialize_logger()

    @property
    def purpose(self) -> str:
        return "Manages overarching research projects."

    def _get_project(self, db: Connection, project_id: int, request_id: str) -> dict:
        project = self.queryagent.execute_query(
            db_connection = db,
            query = self.res_query.GETPROJ,
            params = (project_id,)
        )
        if not project:
            raise NotFound("Research project not found", request_id = request_id)
        return project

    def _ok(self, request_id: str, message: str, data: Any = None):
        return ResponseModel(
            server_status_code = status.HTTP_200_OK,
            request_id = request_id,
            api_data = APIResponse(
                api_status_code = 20000,
                api_status_message = message,
                data = data
            )
        ).to_json_response()

    def create_research_project(self, db: Connection, request_id: str, started_on: Optional[datetime], expected_end_time: datetime, actual_end_time: Optional[datetime], is_tentative: Optional[bool], started_by: Optional[int], project_title: str, description: Optional[str]) -> ResponseModel[ResearchActResponse]:
        self.res_service_logger.info("Calling for creation of project [{}]".format(project_title))

        self.queryagent.execute_query(
            db_connection = db,
            query = self.res_query.CREATEPROJ,
            params = (started_on, expected_end_time, actual_end_time, is_tentative, started_by, project_title, description)
        )
        project = self.queryagent.execute_query(
            db_connection = db,
            query = self.res_query.GETLATEST
        )
        if not project:
            raise APIException(request_id = request_id)

        self.res_service_logger.info("Create /research/add [{}] - Project created successfully for Project: {}".format(request_id, project_title))
        return ResponseModel(
            server_status_code = status.HTTP_201_CREATED,
            request_id = request_id,
            api_data = APIResponse(
                api_status_code = 20100,
                api_status_message = "Project created successfully",
                data = ResearchActResponse(**project)
            )
        ).to_json_response()

    def list_research_projects(self, db: Connection, request_id: str) -> ResponseModel[list[ResearchActResponse]]:
        projects = self.queryagent.execute_query(
            db_connection = db,
            query = self.res_query.GETALLPROJ,
            return_single = False
        ) or []
        return self._ok(request_id, "Projects retrieved successfully", [ResearchActResponse(**p) for p in projects])

    def update_research_project(self, db: Connection, request_id: str, project_id: int, column_name: str, new_value: Any) -> ResponseModel[ResearchActResponse]:
        self.res_service_logger.info("Calling for update of project [{}]".format(project_id))

        # column_name is formatted into the SQL, so it must be whitelisted
        if column_name not in RESEARCHPROJ_COLTYPES:
            raise InvalidInput("Column of that name not found", request_id = request_id)

        self._get_project(db, project_id, request_id)
        self.queryagent.execute_query(
            db_connection = db,
            query = self.res_query.UPDATEPROJ.format(column_name = column_name),
            params = (new_value, project_id)
        )
        project = self._get_project(db, project_id, request_id)

        self.res_service_logger.info("PUT /research/update [{}] - Project updated successfully for Project: {}".format(request_id, project_id))
        return self._ok(request_id, "Project updated successfully", ResearchActResponse(**project))

    def get_research_project(self, db: Connection, request_id: str, project_id: int) -> ResponseModel[ResearchActResponse]:
        self.res_service_logger.info("Calling for read of project [{}]".format(project_id))
        project = self._get_project(db, project_id, request_id)
        return self._ok(request_id, "Project read successfully", ResearchActResponse(**project))

    def delete_research_project(self, db: Connection, request_id: str, project_id: int) -> ResponseModel:
        self.res_service_logger.info("Calling for delete of project [{}]".format(project_id))

        project = self._get_project(db, project_id, request_id)

        # Experiments go first: their deliverable FK is ON DELETE RESTRICT, which would block the cascade from Research
        db.begin()
        try:
            self.queryagent.execute_query(
                db_connection = db,
                query = self.res_query.DELPROJEXPERIMENTS,
                params = (project_id,)
            )
            self.queryagent.execute_query(
                db_connection = db,
                query = self.res_query.DELPROJ,
                params = (project_id,)
            )
            db.commit()
        except Exception:
            db.rollback()
            raise

        self.res_service_logger.info("DELETE /research/remove [{}] - Project removed successfully for Project: {}".format(request_id, project_id))
        return self._ok(request_id, "Project removed successfully", ResearchActResponse(**project))

    def _is_assigned(self, db: Connection, project_id: int, user_id: int) -> bool:
        return bool(self.queryagent.execute_query(
            db_connection = db,
            query = self.res_query.GETUSERASSIGNMENT,
            params = (project_id, user_id)
        ))

    def assign_user(self, db: Connection, project_id: int, user_id: int, request_id: str) -> ResponseModel:
        self.res_service_logger.info("Calling for assignment of User [{}] to Project [{}]".format(user_id, project_id))

        self._get_project(db, project_id, request_id)
        if not self.queryagent.execute_query(
            db_connection = db,
            query = self.res_query.USEREXIST,
            params = (user_id,)
        ):
            raise NotFound("User not found", request_id = request_id)
        if self._is_assigned(db, project_id, user_id):
            raise AlreadyAssigned("User is already assigned to this project", request_id = request_id)

        self.queryagent.execute_query(
            db_connection = db,
            query = self.res_query.CREATEUSERASSIGNMENT,
            params = (project_id, user_id)
        )

        self.res_service_logger.info("ASSIGN /research [{}] - Project assigned successfully for Project: {}, User: {}".format(request_id, project_id, user_id))
        return self._ok(request_id, "Project assigned successfully")

    def deassign_user(self, db: Connection, project_id: int, user_id: int, request_id: str) -> ResponseModel:
        self.res_service_logger.info("Calling for removal of User [{}] from Project [{}]".format(user_id, project_id))

        self._get_project(db, project_id, request_id)
        if not self._is_assigned(db, project_id, user_id):
            raise NotFound("Assignment does not exist", request_id = request_id)

        self.queryagent.execute_query(
            db_connection = db,
            query = self.res_query.DELETEUSERASSIGNMENT,
            params = (project_id, user_id)
        )

        self.res_service_logger.info("DEASSIGN /research [{}] - Project de-assigned successfully for Project: {}, User: {}".format(request_id, project_id, user_id))
        return self._ok(request_id, "Assignment removed successfully")

    def list_user(self, db: Connection, project_id: int, request_id: str) -> ResponseModel[ProjectPPL]:
        self.res_service_logger.info("Calling for read of Users associated with Project [{}]".format(project_id))

        self._get_project(db, project_id, request_id)
        users = self.queryagent.execute_query(
            db_connection = db,
            query = self.res_query.SHOWASSIGNEDUSERS,
            params = (project_id,),
            return_single = False
        ) or []

        return self._ok(request_id, "People retrieved", ProjectPPL(output = [UserResponse(**user) for user in users]))
