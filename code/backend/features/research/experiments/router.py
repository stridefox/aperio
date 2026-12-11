# features/research/experiments/router.py
# API routes (FastAPI router) for the 'research/experiments' feature.
# Every route uses ActingDB, so the triggers and the audit log record the logged-in user.

# Importing the necessary modules
from fastapi import APIRouter, Query, Request, status
from typing import Annotated, List

# Importing from local modules
from core.logging import Logger
from core.requesthelper import RequestIDGenerator
from core.response_model import ResponseModel
from features.research.dependencies import ActingDB
from features.research.experiments.interfaces import ExperimentInterface
from features.research.experiments.services import ExperimentService
from features.research.experiments.schema.input import ExperimentResultsInput, ExperimentInput
from features.research.experiments.schema.response import ExperimentResponse, ExperimentResultsResponse

# Creating a router
experiment_router = APIRouter(prefix = "/research.experiments", tags = ["Experiments"])

# Creating a logger for the application
experiment_logger = Logger("experiment_logger").initialize_logger()

# Setting a research.experiment service instance
experiment_service: ExperimentInterface = ExperimentService()
assert isinstance(experiment_service, ExperimentInterface)

# Storing the request ID dependency
req_id = RequestIDGenerator().request_id

Limit = Annotated[int, Query(ge = 1, le = 100)]
Offset = Annotated[int, Query(ge = 0)]


@experiment_router.post(
    path = "/add",
    status_code = status.HTTP_201_CREATED,
    response_model = ResponseModel[ExperimentResponse]
)
def create_experimentdetails(request: Request, db: ActingDB, experiment_info: ExperimentInput, request_id: req_id):
    experiment_logger.info("POST /research.experiments/add [{}] - Experiment creation requested".format(request_id))
    return experiment_service.create_experimentdetails(db, request_id, experiment_info, request.state.user_info)

@experiment_router.get(
    path = "/view/{experiment_id}",
    status_code = status.HTTP_200_OK,
    response_model = ResponseModel[ExperimentResponse]
)
def get_experimentdetails(experiment_id: int, db: ActingDB, request_id: req_id):
    return experiment_service.get_experimentdetails(db, request_id, experiment_id)

@experiment_router.get(
    path = "/view/deliverable/{deliverable_id}",
    status_code = status.HTTP_200_OK,
    response_model = ResponseModel[List[ExperimentResponse]]
)
def list_deliverable_experiments(deliverable_id: int, db: ActingDB, request_id: req_id, limit: Limit = 10, offset: Offset = 0):
    return experiment_service.list_deliverable_experiments(db, request_id, deliverable_id, offset, limit)

@experiment_router.get(
    path = "/view/research/{research_id}",
    status_code = status.HTTP_200_OK,
    response_model = ResponseModel[List[ExperimentResponse]]
)
def list_project_experiments(research_id: int, db: ActingDB, request_id: req_id, limit: Limit = 10, offset: Offset = 0):
    return experiment_service.list_project_experiments(db, request_id, research_id, offset, limit)

@experiment_router.put(
    path = "/update/{experiment_id}",
    status_code = status.HTTP_200_OK,
    response_model = ResponseModel[ExperimentResponse]
)
def update_experimentdetails(experiment_id: int, experiment_info: ExperimentInput, db: ActingDB, request_id: req_id):
    experiment_logger.info("PUT /research.experiments/update/{} [{}] - Experiment update requested".format(experiment_id, request_id))
    return experiment_service.update_experimentdetails(db, request_id, experiment_id, experiment_info)

@experiment_router.delete(
    path = "/delete/{experiment_id}",
    status_code = status.HTTP_200_OK,
    response_model = ResponseModel[ExperimentResponse]
)
def delete_experimentdetails(experiment_id: int, db: ActingDB, request_id: req_id):
    experiment_logger.info("DELETE /research.experiments/delete/{} [{}] - Experiment deletion requested".format(experiment_id, request_id))
    return experiment_service.delete_experimentdetails(db, request_id, experiment_id)

@experiment_router.post(
    path = "/results/add/{experiment_id}",
    status_code = status.HTTP_201_CREATED,
    response_model = ResponseModel[ExperimentResultsResponse]
)
def create_experiment_results(experiment_id: int, exp_result_info: ExperimentResultsInput, db: ActingDB, request_id: req_id):
    """
    Add a new result.

    Args:
        experiment_id (int): The experiment the result belongs to.
        exp_result_info (ExperimentResultsInput): Entry.
    """
    experiment_logger.info("POST /research.experiments/results/add/{} [{}] - Result creation requested".format(experiment_id, request_id))
    return experiment_service.create_experiment_results(db, request_id, experiment_id, exp_result_info)

@experiment_router.get(
    path = "/results/view/{experiment_id}",
    status_code = status.HTTP_200_OK,
    response_model = ResponseModel[List[ExperimentResultsResponse]]
)
def list_experiment_results(experiment_id: int, db: ActingDB, request_id: req_id, limit: Limit = 50, offset: Offset = 0):
    return experiment_service.list_experiment_results(db, request_id, experiment_id, offset, limit)

@experiment_router.put(
    path = "/results/update/{result_id}",
    status_code = status.HTTP_200_OK,
    response_model = ResponseModel[ExperimentResultsResponse]
)
def edit_experiment_result(result_id: int, exp_result_info: ExperimentResultsInput, db: ActingDB, request_id: req_id):
    """
    Edit one experiment result.

    Args:
        result_id (int): The result to edit.
        exp_result_info (ExperimentResultsInput): New values.
    """
    experiment_logger.info("PUT /research.experiments/results/update/{} [{}] - Result update requested".format(result_id, request_id))
    return experiment_service.edit_experiment_result(db, request_id, result_id, exp_result_info)

@experiment_router.delete(
    path = "/results/delete/{result_id}",
    status_code = status.HTTP_200_OK,
    response_model = ResponseModel[ExperimentResultsResponse]
)
def delete_experiment_result(result_id: int, db: ActingDB, request_id: req_id):
    """
    Deletes one experiment result.

    Args:
        result_id (int): The result to delete.
    """
    experiment_logger.info("DELETE /research.experiments/results/delete/{} [{}] - Result deletion requested".format(result_id, request_id))
    return experiment_service.delete_experiment_result(db, request_id, result_id)
