"""
features/research/deliverables/router.py

Implements the router associated with the deliverables feature.
"""

# Importing the necessary modules 
from fastapi import APIRouter, Query, Request, status
from typing import Annotated, List

# Importing from local modules 
from core.logging import Logger
from core.requesthelper import RequestIDGenerator
from core.response_model import ResponseModel
from database.researchinfo.connection import RelationalDatabaseConnection
from features.research.deliverables.interfaces import DeliverablesInterface
from features.research.deliverables.services import DeliverablesService
from features.research.deliverables.schema.input import DeliverableInput, TaskAssignment
from features.research.deliverables.schema.response import DeliverablesResponse, ResearchUserResponse

# Creating a router
deliverables_router = APIRouter(prefix = "/research.deliverables", tags = ["Deliverables"])

# Creating a logger for the application 
deliverables_logger = Logger("deliverables_logger").initialize_logger()

# Setting a research.deliverables service instance 
deliverables_service: DeliverablesInterface = DeliverablesService()
assert isinstance(deliverables_service, DeliverablesInterface)

# Storing the database connection and request ID dependency
db_conn = RelationalDatabaseConnection().db_connection
req_id = RequestIDGenerator().request_id

@deliverables_router.post(
    path = "/add", 
    status_code = status.HTTP_201_CREATED, 
    response_model = ResponseModel[DeliverablesResponse]
)
def create_deliverable(
    request: Request,
    db: db_conn,
    deliverable_data: DeliverableInput,
    request_id: req_id
):
    # Calling the service layer function to create a deliverable
    return deliverables_service.create_deliverable(db, deliverable_data, request.state.user_info, request_id)

@deliverables_router.get(
    path = "/view/{deliverable_id}",
    status_code = status.HTTP_200_OK,
    response_model = ResponseModel[DeliverablesResponse]
)
def get_deliverable(
    deliverable_id: int,
    db: db_conn,
    request_id: req_id
):
    # Calling the service layer function to get a deliverable
    return deliverables_service.get_deliverable(db, deliverable_id, request_id)

@deliverables_router.get(
    path = "/view/research/{research_id}",
    status_code = status.HTTP_200_OK,
    response_model = ResponseModel[List[DeliverablesResponse]]
)
def list_deliverables(
    research_id: int,
    db: db_conn,
    request_id: req_id,
    limit: Annotated[int, Query(ge = 1, le = 100)] = 10,
    offset: Annotated[int, Query(ge = 0)] = 0
):
    # Calling the service layer function to list a project's deliverables
    return deliverables_service.list_deliverables(db, research_id, request_id, limit, offset)

@deliverables_router.put(
    path = "/update/{deliverable_id}",
    status_code = status.HTTP_200_OK,
    response_model = ResponseModel[DeliverablesResponse]
)
def update_deliverable(
    request: Request,
    deliverable_id: int,
    deliverable_data: DeliverableInput,
    db: db_conn,
    request_id: req_id
):
    # Calling the service layer function to update a deliverable
    return deliverables_service.update_deliverable(db, deliverable_id, deliverable_data, request.state.user_info, request_id)

@deliverables_router.delete(
    path = "/delete/{deliverable_id}",
    status_code = status.HTTP_200_OK,
    response_model = ResponseModel[DeliverablesResponse]
)
def delete_deliverable(
    deliverable_id: int,
    db: db_conn,
    request_id: req_id
):
    # Calling the service layer function to delete a deliverable
    return deliverables_service.delete_deliverable(db, deliverable_id, request_id)

@deliverables_router.post(
    path = "/assign",
    status_code = status.HTTP_201_CREATED,
    response_model = ResponseModel[TaskAssignment]
)
def assign_task(
    request: Request,
    task_data: TaskAssignment,
    db: db_conn,
    request_id: req_id
):
    # Calling the service layer function to assign a deliverable to a user
    return deliverables_service.assign_task(db, task_data, request.state.user_info, request_id)

@deliverables_router.delete(
    path = "/unassign",
    status_code = status.HTTP_200_OK,
    response_model = ResponseModel[TaskAssignment]
)
def deassign_task(
    task_data: TaskAssignment,
    db: db_conn,
    request_id: req_id
):
    # Calling the service layer function to remove a user from a deliverable
    return deliverables_service.deassign_task(db, task_data, request_id)

@deliverables_router.get(
    path = "/view/{deliverable_id}/assignees",
    status_code = status.HTTP_200_OK,
    response_model = ResponseModel[List[ResearchUserResponse]]
)
def list_assignees(
    deliverable_id: int,
    db: db_conn,
    request_id: req_id,
    limit: Annotated[int, Query(ge = 1, le = 100)] = 10,
    offset: Annotated[int, Query(ge = 0)] = 0
):
    # Calling the service layer function to list a deliverable's assignees
    return deliverables_service.list_assignees(db, deliverable_id, request_id, limit, offset)
