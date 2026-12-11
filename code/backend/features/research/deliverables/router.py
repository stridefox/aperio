# features/research/deliverables/router.py
# API routes (FastAPI router) for research deliverables and task assignments.
from typing import Annotated

from fastapi import APIRouter, Query, status

from core.requesthelper import RequestIDGenerator
from core.response_model import ResponseModel
from features.research.dependencies import ActingDB
from features.research.deliverables.interfaces import DeliverableInterface
from features.research.deliverables.schema.input import AssignTask, CreateDeliverableDetails, UpdateDeliverableDetails
from features.research.deliverables.schema.response import DeliverableResponse, DeliverableResponseList, DUserList
from features.research.deliverables.services import DeliverableService

deliverables_router = APIRouter(prefix = "/research/deliverables", tags = ["Deliverables"])

deliverable_service: DeliverableInterface = DeliverableService()
assert isinstance(deliverable_service, DeliverableInterface)

req_id = RequestIDGenerator().request_id


@deliverables_router.post("/add", status_code = status.HTTP_201_CREATED, response_model = ResponseModel[DeliverableResponse])
def add_deliverable(body: CreateDeliverableDetails, db: ActingDB, request_id: req_id):
    return deliverable_service.create_deliverable(db, body.research_id, request_id, body.model_dump())


@deliverables_router.get("/view/all", response_model = ResponseModel[DeliverableResponseList])
def list_deliverables(research_id: Annotated[int, Query(gt = 0)], db: ActingDB, request_id: req_id):
    return deliverable_service.list_deliverables(db, research_id, request_id)


@deliverables_router.get("/view/{deliverable_id}", response_model = ResponseModel[DeliverableResponse])
def get_deliverable(deliverable_id: int, db: ActingDB, request_id: req_id):
    return deliverable_service.get_deliverable(db, deliverable_id, request_id)


@deliverables_router.put("/update", response_model = ResponseModel[DeliverableResponse])
def update_deliverable(body: UpdateDeliverableDetails, db: ActingDB, request_id: req_id):
    return deliverable_service.update_deliverable(db, body.deliverable_id, request_id, body.column_name, body.new_value)


@deliverables_router.delete("/remove/{deliverable_id}", response_model = ResponseModel[DeliverableResponse])
def remove_deliverable(deliverable_id: int, db: ActingDB, request_id: req_id):
    return deliverable_service.delete_deliverable(db, deliverable_id, request_id)


@deliverables_router.get("/assignees/{deliverable_id}", response_model = ResponseModel[DUserList])
def list_assignees(deliverable_id: int, db: ActingDB, request_id: req_id):
    return deliverable_service.list_assignees(db, deliverable_id, request_id)


@deliverables_router.post("/assignees/add", response_model = ResponseModel)
def assign_user(body: AssignTask, db: ActingDB, request_id: req_id):
    return deliverable_service.assign_task(db, body.deliverable_id, body.user_id, request_id)


@deliverables_router.delete("/assignees/remove/{deliverable_id}/{user_id}", response_model = ResponseModel)
def unassign_user(deliverable_id: int, user_id: int, db: ActingDB, request_id: req_id):
    return deliverable_service.deassign_task(db, deliverable_id, user_id, request_id)
