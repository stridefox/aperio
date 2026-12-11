"""
/features/research/deliverables/services.py

Business logic for research deliverables and task assignments. Called by the router.
"""
# Importing the necessary modules
from fastapi import status
from pymysql.connections import Connection

# Importing from local modules
from core.response_model import ResponseModel, APIResponse
from core.logging import Logger
from database.query_executor import QueryExecutor
from features.auth.schema.input import UserInformation
from features.research.deliverables.query import DeliverableQuery
from features.research.exceptions import NotFound
from features.research.deliverables.schema.input import DeliverableInput, TaskAssignment
from features.research.deliverables.schema.response import DeliverablesResponse, ResearchUserResponse
from features.research.deliverables.interfaces import DeliverablesInterface
from features.research.deliverables.exceptions import (
    DeliverableCreationError,
    TaskAlreadyAssigned,
    TaskAssignmentNotFound
)

class DeliverablesService(DeliverablesInterface):
    queryagent = QueryExecutor()
    deliverable_query = DeliverableQuery()
    res_service_logger = Logger("res_service_logger").initialize_logger()


    @property
    def purpose(self) -> str:
        return "Managing the deliverables associated with research projects."

    def _get_existing_deliverable(
        self,
        db: Connection,
        deliverable_id: int,
        request_id: str
    ) -> dict:
        """
        Helper method to fetch a deliverable by its ID, raising NotFound if it does not exist.
        """
        deliverable = self.queryagent.execute_query(
            db_connection = db,
            query = self.deliverable_query.GET_DELIVERABLE_BY_ID,
            params = (deliverable_id,)
        )

        if not deliverable:
            self.res_service_logger.error("Deliverable {} not found [{}]".format(deliverable_id, request_id))
            raise NotFound(
                request_id = request_id,
                api_status_message = "Deliverable not found"
            )

        return deliverable

    def _check_user_exists(
        self,
        db: Connection,
        user_id: int,
        request_id: str
    ):
        """
        Helper method to check that a user exists, raising NotFound if it does not.
        """
        user = self.queryagent.execute_query(
            db_connection = db,
            query = self.deliverable_query.GET_USER_BY_ID,
            params = (user_id,)
        )

        if not user:
            self.res_service_logger.error("User {} not found [{}]".format(user_id, request_id))
            raise NotFound(
                request_id = request_id,
                api_status_message = "User not found"
            )

    def create_deliverable(
        self,
        db: Connection,
        deliverable_data: DeliverableInput,
        user_info: UserInformation,
        request_id: str
    ):
        self.res_service_logger.info("Adding a new deliverable [{}]".format(request_id))

        # Query to create the deliverable
        self.queryagent.execute_query(
            db_connection = db,
            query = self.deliverable_query.CREATE_DELIVERABLE,
            params = (
                deliverable_data.research_id,
                deliverable_data.original_due,
                deliverable_data.completion_date,
                deliverable_data.title,
                deliverable_data.deliverable_desc,
                deliverable_data.completion_status,
                deliverable_data.notes,
                user_info.user_id
            )
        )

        # Query to get the added data
        verify_query = self.queryagent.execute_query(
            db_connection = db,
            query = self.deliverable_query.GET_LATEST_DELIVERABLE
        )

        if verify_query:
            self.res_service_logger.info("Deliverable added successfully [{}]".format(request_id))
            return ResponseModel(
                server_status_code = status.HTTP_201_CREATED,
                request_id = request_id,
                api_data = APIResponse(
                    api_status_code = 20100,
                    api_status_message = "Deliverable was added successfully",
                    data = DeliverablesResponse(**verify_query)
                )
            ).to_json_response()

        else:
            self.res_service_logger.error("Failed to add deliverable [{}]".format(request_id))
            raise DeliverableCreationError(request_id = request_id)

    def update_deliverable(
        self,
        db: Connection,
        deliverable_id: int,
        deliverable_data: DeliverableInput,
        user_info: UserInformation,
        request_id: str
    ):
        self.res_service_logger.info("Updating deliverable {} [{}]".format(deliverable_id, request_id))

        # Checking that the deliverable exists
        self._get_existing_deliverable(db, deliverable_id, request_id)

        # Query to update the deliverable
        self.queryagent.execute_query(
            db_connection = db,
            query = self.deliverable_query.UPDATE_DELIVERABLE,
            params = (
                deliverable_data.research_id,
                deliverable_data.original_due,
                deliverable_data.completion_date,
                deliverable_data.title,
                deliverable_data.deliverable_desc,
                deliverable_data.completion_status,
                deliverable_data.notes,
                user_info.user_id,
                deliverable_id
            )
        )

        # Query to get the updated data
        updated = self._get_existing_deliverable(db, deliverable_id, request_id)

        self.res_service_logger.info("Deliverable updated successfully [{}]".format(request_id))
        return ResponseModel(
            server_status_code = status.HTTP_200_OK,
            request_id = request_id,
            api_data = APIResponse(
                api_status_code = 20000,
                api_status_message = "Deliverable updated successfully",
                data = DeliverablesResponse(**updated)
            )
        ).to_json_response()

    def delete_deliverable(
        self,
        db: Connection,
        deliverable_id: int,
        request_id: str
    ):
        self.res_service_logger.info("Deleting deliverable {} [{}]".format(deliverable_id, request_id))

        # Getting the deliverable before it is removed, so it can be returned
        deliverable = self._get_existing_deliverable(db, deliverable_id, request_id)

        # Query to delete the deliverable (task assignments are removed by ON DELETE CASCADE)
        self.queryagent.execute_query(
            db_connection = db,
            query = self.deliverable_query.DELETE_DELIVERABLE,
            params = (deliverable_id,)
        )

        self.res_service_logger.info("Deliverable deleted successfully [{}]".format(request_id))
        return ResponseModel(
            server_status_code = status.HTTP_200_OK,
            request_id = request_id,
            api_data = APIResponse(
                api_status_code = 20000,
                api_status_message = "Deliverable deleted successfully",
                data = DeliverablesResponse(**deliverable)
            )
        ).to_json_response()

    def get_deliverable(
        self,
        db: Connection,
        deliverable_id: int,
        request_id: str
    ):
        deliverable = self._get_existing_deliverable(db, deliverable_id, request_id)

        self.res_service_logger.info("Deliverable retrieved successfully [{}]".format(request_id))
        return ResponseModel(
            server_status_code = status.HTTP_200_OK,
            request_id = request_id,
            api_data = APIResponse(
                api_status_code = 20000,
                api_status_message = "Deliverable retrieved successfully",
                data = DeliverablesResponse(**deliverable)
            )
        ).to_json_response()

    def assign_task(
        self,
        db: Connection,
        task_data: TaskAssignment,
        user_info: UserInformation,
        request_id: str
    ):
        self.res_service_logger.info(
            "Assigning deliverable {} to user {} [{}]".format(task_data.deliverable_id, task_data.user_id, request_id)
        )

        # Checking that both the deliverable and the user exist
        self._get_existing_deliverable(db, task_data.deliverable_id, request_id)
        self._check_user_exists(db, task_data.user_id, request_id)

        # Checking that the user is not already assigned
        existing = self.queryagent.execute_query(
            db_connection = db,
            query = self.deliverable_query.GET_TASK_ASSIGNMENT,
            params = (task_data.deliverable_id, task_data.user_id)
        )

        if existing:
            self.res_service_logger.error("User already assigned to deliverable [{}]".format(request_id))
            raise TaskAlreadyAssigned(request_id = request_id)

        # Query to create the assignment
        self.queryagent.execute_query(
            db_connection = db,
            query = self.deliverable_query.CREATE_TASK_ASSIGNMENT,
            params = (task_data.deliverable_id, task_data.user_id, user_info.user_id)
        )

        self.res_service_logger.info("Task assigned successfully [{}]".format(request_id))
        return ResponseModel(
            server_status_code = status.HTTP_201_CREATED,
            request_id = request_id,
            api_data = APIResponse(
                api_status_code = 20100,
                api_status_message = "Task assigned successfully",
                data = task_data
            )
        ).to_json_response()

    def deassign_task(
        self,
        db: Connection,
        task_data: TaskAssignment,
        request_id: str
    ):
        self.res_service_logger.info(
            "Removing user {} from deliverable {} [{}]".format(task_data.user_id, task_data.deliverable_id, request_id)
        )

        # Checking that the assignment exists
        existing = self.queryagent.execute_query(
            db_connection = db,
            query = self.deliverable_query.GET_TASK_ASSIGNMENT,
            params = (task_data.deliverable_id, task_data.user_id)
        )

        if not existing:
            self.res_service_logger.error("Task assignment not found [{}]".format(request_id))
            raise TaskAssignmentNotFound(request_id = request_id)

        # Query to delete the assignment
        self.queryagent.execute_query(
            db_connection = db,
            query = self.deliverable_query.DELETE_TASK_ASSIGNMENT,
            params = (task_data.deliverable_id, task_data.user_id)
        )

        self.res_service_logger.info("Task unassigned successfully [{}]".format(request_id))
        return ResponseModel(
            server_status_code = status.HTTP_200_OK,
            request_id = request_id,
            api_data = APIResponse(
                api_status_code = 20000,
                api_status_message = "Task unassigned successfully",
                data = task_data
            )
        ).to_json_response()

    def _get_next_page_url(
        self,
        db: Connection,
        count_query: str,
        count_params: tuple,
        base_path: str,
        limit: int,
        skip: int
    ) -> str | None:
        """
        Helper method to check if there are more records after the current page
        and return the URL of the next page if so.
        """
        count = self.queryagent.execute_query(
            db_connection = db,
            query = count_query,
            params = count_params
        )

        if count and count.get("total", 0) > skip + limit:
            return "{}?limit={}&offset={}".format(base_path, limit, skip + limit)
        return None

    def list_deliverables(
        self,
        db: Connection,
        research_id: int,
        request_id: str,
        limit: int = 10,
        skip: int = 0
    ):
        deliverables = self.queryagent.execute_query(
            db_connection = db,
            query = self.deliverable_query.GET_DELIVERABLES_BY_RESEARCH,
            params = (research_id, limit, skip),
            return_single = False
        )

        # Checking if there are more deliverables beyond this page
        next_available_url = self._get_next_page_url(
            db = db,
            count_query = self.deliverable_query.COUNT_DELIVERABLES_BY_RESEARCH,
            count_params = (research_id,),
            base_path = "/research.deliverables/view/research/{}".format(research_id),
            limit = limit,
            skip = skip
        )

        self.res_service_logger.info("Deliverables retrieved successfully [{}]".format(request_id))
        return ResponseModel(
            server_status_code = status.HTTP_200_OK,
            request_id = request_id,
            api_url = next_available_url,
            api_data = APIResponse(
                api_status_code = 20000,
                api_status_message = "Deliverables retrieved successfully",
                data = [DeliverablesResponse(**deliverable) for deliverable in (deliverables or [])]
            )
        ).to_json_response()

    def list_assignees(
        self,
        db: Connection,
        deliverable_id: int,
        request_id: str,
        limit: int = 10,
        skip: int = 0
    ):
        # Checking that the deliverable exists
        self._get_existing_deliverable(db, deliverable_id, request_id)

        assignees = self.queryagent.execute_query(
            db_connection = db,
            query = self.deliverable_query.GET_ASSIGNED_USERS,
            params = (deliverable_id, limit, skip),
            return_single = False
        )

        # Checking if there are more assignees beyond this page
        next_available_url = self._get_next_page_url(
            db = db,
            count_query = self.deliverable_query.COUNT_ASSIGNED_USERS,
            count_params = (deliverable_id,),
            base_path = "/research.deliverables/view/{}/assignees".format(deliverable_id),
            limit = limit,
            skip = skip
        )

        self.res_service_logger.info("Assignees retrieved successfully [{}]".format(request_id))
        return ResponseModel(
            server_status_code = status.HTTP_200_OK,
            request_id = request_id,
            api_url = next_available_url,
            api_data = APIResponse(
                api_status_code = 20000,
                api_status_message = "Assignees retrieved successfully",
                data = [ResearchUserResponse(**assignee) for assignee in (assignees or [])]
            )
        ).to_json_response()
