# features/research/deliverables/services.py
# Business logic for research deliverables and task assignments. Called by the router.
from typing import Any

from fastapi import status
from pymysql.connections import Connection

from core.exceptions import APIException
from core.logging import Logger
from core.response_model import ResponseModel, APIResponse
from database.query_executor import QueryExecutor
from features.research.deliverables.interfaces import DeliverableInterface
from features.research.deliverables.query import DeliverableQuery
from features.research.deliverables.schema.input import DELIVERABLEDETAILS_COLTYPES
from features.research.deliverables.schema.response import DeliverableResponseList, DUserList, DeliverableResponse
from features.research.exceptions import NotFound, InvalidInput, AlreadyAssigned
from features.users.schema.response import UserResponse

REQUIRED_DELIVERABLE_FIELDS = ("original_due", "title", "completion_status")


class DeliverableService(DeliverableInterface):
    queryagent = QueryExecutor()
    res_query = DeliverableQuery()
    res_service_logger = Logger("deliverable_service_logger").initialize_logger()

    @property
    def purpose(self) -> str:
        return "Managing the deliverables associated with research projects."

    def _get_deliverable(self, db: Connection, deliverable_id: int, request_id: str) -> dict:
        deliverable = self.queryagent.execute_query(
            db_connection = db,
            query = self.res_query.GETDELIVERABLE,
            params = (deliverable_id,)
        )
        if not deliverable:
            raise NotFound("Deliverable not found", request_id = request_id)
        return deliverable

    def _is_assigned(self, db: Connection, deliverable_id: int, user_id: int) -> bool:
        return bool(self.queryagent.execute_query(
            db_connection = db,
            query = self.res_query.GETTASKASSIGNMENT,
            params = (deliverable_id, user_id)
        ))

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

    def create_deliverable(self, db: Connection, research_id: int, request_id: str, deliverable_data: dict) -> ResponseModel[DeliverableResponse]:
        self.res_service_logger.info("Calling for creation of deliverable for Project [{}]".format(research_id))

        unknown = set(deliverable_data) - set(DELIVERABLEDETAILS_COLTYPES) - {"research_id"}
        if unknown:
            raise InvalidInput("Unknown column(s): {}".format(", ".join(sorted(unknown))), request_id = request_id)
        missing = [field for field in REQUIRED_DELIVERABLE_FIELDS if deliverable_data.get(field) is None]
        if missing:
            raise InvalidInput("Missing required field(s): {}".format(", ".join(missing)), request_id = request_id)

        self.queryagent.execute_query(
            db_connection = db,
            query = self.res_query.CREATEDELIVERABLE,
            params = (
                research_id,
                deliverable_data["original_due"],
                deliverable_data.get("started_on"),
                deliverable_data.get("completion_date"),
                deliverable_data["title"],
                deliverable_data.get("deliverable_desc"),
                deliverable_data["completion_status"],
                deliverable_data.get("notes") or ""
            )
        )
        deliverable = self.queryagent.execute_query(
            db_connection = db,
            query = self.res_query.GETLATEST
        )
        if not deliverable:
            raise APIException(request_id = request_id)

        self.res_service_logger.info("Create /research/add [{}] - Deliverable created successfully for Project: {}".format(request_id, research_id))
        return ResponseModel(
            server_status_code = status.HTTP_201_CREATED,
            request_id = request_id,
            api_data = APIResponse(
                api_status_code = 20100,
                api_status_message = "Deliverable created successfully",
                data = DeliverableResponse(**deliverable)
            )
        ).to_json_response()

    def update_deliverable(self, db: Connection, deliverable_id: int, request_id: str, column_name: str, new_value: Any) -> ResponseModel:
        self.res_service_logger.info("Calling for update of Deliverable [{}]".format(deliverable_id))

        # column_name is formatted into the SQL, so it must be whitelisted
        if column_name not in DELIVERABLEDETAILS_COLTYPES:
            raise InvalidInput("Column of that name not found", request_id = request_id)

        self._get_deliverable(db, deliverable_id, request_id)
        self.queryagent.execute_query(
            db_connection = db,
            query = self.res_query.UPDATEDELIVERABLE.format(column_name = column_name),
            params = (new_value, deliverable_id)
        )
        deliverable = self._get_deliverable(db, deliverable_id, request_id)

        self.res_service_logger.info("PUT /research/update [{}] - Deliverable updated successfully for Deliverable: {}".format(request_id, deliverable_id))
        return self._ok(request_id, "Deliverable updated successfully", DeliverableResponse(**deliverable))

    def delete_deliverable(self, db: Connection, deliverable_id: int, request_id: str) -> ResponseModel:
        self.res_service_logger.info("Calling for delete of deliverable [{}]".format(deliverable_id))

        deliverable = self._get_deliverable(db, deliverable_id, request_id)
        try:
            self.queryagent.execute_query(
                db_connection = db,
                query = self.res_query.DELETEDELIVERABLE,
                params = (deliverable_id,)
            )
        except APIException as e:
            e.request_id = request_id
            raise

        self.res_service_logger.info("DELETE /research/remove [{}] - Deliverable removed successfully for Deliverable: {}".format(request_id, deliverable_id))
        return self._ok(request_id, "Deliverable removed successfully", DeliverableResponse(**deliverable))

    def get_deliverable(self, db: Connection, deliverable_id: int, request_id: str) -> ResponseModel[DeliverableResponse]:
        self.res_service_logger.info("Calling for read of deliverable [{}]".format(deliverable_id))
        deliverable = self._get_deliverable(db, deliverable_id, request_id)
        return self._ok(request_id, "Deliverable read successfully", DeliverableResponse(**deliverable))

    def assign_task(self, db: Connection, deliverable_id: int, user_id: int, request_id: str) -> ResponseModel:
        self.res_service_logger.info("Calling for assignment of User [{}] to Deliverable [{}]".format(user_id, deliverable_id))

        self._get_deliverable(db, deliverable_id, request_id)
        if not self.queryagent.execute_query(
            db_connection = db,
            query = self.res_query.USEREXIST,
            params = (user_id,)
        ):
            raise NotFound("User not found", request_id = request_id)
        if self._is_assigned(db, deliverable_id, user_id):
            raise AlreadyAssigned("User is already assigned to this deliverable", request_id = request_id)

        self.queryagent.execute_query(
            db_connection = db,
            query = self.res_query.CREATETASKASSIGNMENT,
            params = (deliverable_id, user_id)
        )

        self.res_service_logger.info("ASSIGN /research [{}] - Deliverable assigned successfully for Deliverable: {}, User: {}".format(request_id, deliverable_id, user_id))
        return self._ok(request_id, "Deliverable assigned successfully")

    def deassign_task(self, db: Connection, deliverable_id: int, user_id: int, request_id: str) -> ResponseModel:
        self.res_service_logger.info("Calling for removal of User [{}] from Deliverable [{}]".format(user_id, deliverable_id))

        self._get_deliverable(db, deliverable_id, request_id)
        if not self._is_assigned(db, deliverable_id, user_id):
            raise NotFound("Assignment does not exist", request_id = request_id)

        self.queryagent.execute_query(
            db_connection = db,
            query = self.res_query.DELETETASKASSIGNMENT,
            params = (deliverable_id, user_id)
        )

        self.res_service_logger.info("DEASSIGN /research [{}] - Deliverable de-assigned successfully for Deliverable: {}, User: {}".format(request_id, deliverable_id, user_id))
        return self._ok(request_id, "Assignment removed successfully")

    def list_deliverables(self, db: Connection, research_id: int, request_id: str) -> ResponseModel[DeliverableResponseList]:
        self.res_service_logger.info("Calling for read of Deliverables associated with Project [{}]".format(research_id))

        deliverables = self.queryagent.execute_query(
            db_connection = db,
            query = self.res_query.SHOWMATCHEDDELIVERABLES,
            params = (research_id,),
            return_single = False
        ) or []

        return self._ok(request_id, "Deliverables retrieved successfully",
                        DeliverableResponseList(output = [DeliverableResponse(**d) for d in deliverables]))

    def list_assignees(self, db: Connection, deliverable_id: int, request_id: str) -> ResponseModel[DUserList]:
        self.res_service_logger.info("Calling for read of Users associated with Deliverable [{}]".format(deliverable_id))

        self._get_deliverable(db, deliverable_id, request_id)
        users = self.queryagent.execute_query(
            db_connection = db,
            query = self.res_query.SHOWASSIGNEDUSERS,
            params = (deliverable_id,),
            return_single = False
        ) or []

        return self._ok(request_id, "Assignees retrieved successfully",
                        DUserList(output = [UserResponse(**user) for user in users]))
