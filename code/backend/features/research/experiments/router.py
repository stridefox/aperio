# features/research/experiments/router.py
# API routes (FastAPI router) for the 'research/experiments' feature.



# Importing the necessary modules 
from fastapi import APIRouter, Query, Request, status
from typing import Annotated, List

# Importing from local modules 
from core.logging import Logger
from core.requesthelper import RequestIDGenerator
from core.response_model import ResponseModel
from database.researchinfo.connection import RelationalDatabaseConnection
from features.research.experiments.interfaces import ExperimentInterface
from features.research.experiments.services import ExperimentService
from features.research.experiments.schema.input import ExperimentResultsInput, ExperimentInput
from features.research.experiments.schema.response import ExperimentResponse, ExperimentResultsResponse, ExperimentQueryResponse

# Creating a router
experiment_router = APIRouter(prefix = "/research.experiments", tags = ["experiment"])

# Creating a logger for the application 
experiment_logger = Logger("experiment_logger").initialize_logger()

# Setting a research.experiment service instance 
experiment_service: ExperimentInterface = ExperimentService()
assert isinstance(experiment_service, ExperimentInterface)

# Storing the database connection and request ID dependency
db_conn = RelationalDatabaseConnection().db_connection
req_id = RequestIDGenerator().request_id


@experiment_router.post(
    path = "/add", 
    status_code = status.HTTP_201_CREATED, 
    response_model = ResponseModel[ExperimentResponse]
)
def create_experimentdetails(
    request: Request,
    db: db_conn,
    input: ExperimentInput,
    request_id: req_id
):
    # Calling the service layer function to create a deliverable
    return experiment_service.create_experimentdetails(db, request_id, input, request.state.user_info)
 
@experiment_router.get(
    path = "/view",
    status_code = status.HTTP_200_OK,
    response_model = ResponseModel[ExperimentResponse]
)
def get_experimentdetails(
    experiment_id: int,
    db: db_conn,
    request_id: req_id
):
    # Calling the service layer function to get a deliverable
    return experiment_service.get_experimentdetails(db, request_id, experiment_id)

@experiment_router.get(
    path = "/view/research/{deliverable_id}",
    status_code = status.HTTP_200_OK,
    response_model = ResponseModel[List[ExperimentResponse]]
)
def list_deliverable_experiments(
    deliverable_id: int,
    db: db_conn,
    request_id: req_id,
    limit: Annotated[int, Query(ge = 1, le = 100)] = 10,
    offset: Annotated[int, Query(ge = 0)] = 0
):
    
    return experiment_service.list_deliverable_experiments(db, request_id, deliverable_id, limit, offset)

@experiment_router.get(
    path = "/view/research/{research_id}",
    status_code = status.HTTP_200_OK,
    response_model = ResponseModel[List[ExperimentResponse]]
)
def list_project_experiments(
    research_id: int,
    db: db_conn,
    request_id: req_id,
    limit: Annotated[int, Query(ge = 1, le = 100)] = 10,
    offset: Annotated[int, Query(ge = 0)] = 0
):

    return experiment_service.list_project_experiments(db, request_id, research_id, limit, offset)


@experiment_router.put(
    path = "/update/{experiment_id}",
    status_code = status.HTTP_200_OK,
    response_model = ResponseModel[List[ExperimentResponse]]
)
def update_experimentdetails(
    request: Request,
    experiment_id: int,
    input: ExperimentInput,
    db: db_conn,
    request_id: req_id
):
    return experiment_service.update_experimentdetails(db, request_id, experiment_id, input)

@experiment_router.delete(
    path = "/delete/{experiment_id}",
    status_code = status.HTTP_200_OK,
    response_model = ResponseModel[ExperimentResponse]
)
def delete_experimentdetails(
    experiment_id: int,
    db: db_conn,
    request_id: req_id
):
    return experiment_service.delete_experimentdetails(db, request_id, experiment_id)

@experiment_router.post(
    path = "/add", 
    status_code = status.HTTP_201_CREATED, 
    response_model = ResponseModel[ExperimentResultsResponse]
)
def create_experiment_results(
    self, 
    db: db_conn, 
    request_id: str,  
    exp_result_info: ExperimentResultsInput
):
    """
    Add a new result.
    
    Args:
        db (db_conn): The database connection object.
        request_id (int): The ID of the request made. 
        exp_result_info (ExperimentResultsInput): Entry.
    """

    return experiment_service.create_experiment_results(db, request_id, exp_result_info)

@experiment_router.put(
    path = "/update/{experiment_id}",
    status_code = status.HTTP_200_OK,
    response_model = ResponseModel
)
def edit_experiment_result(
        self, 
        db: db_conn,
        request_id: str, 
        experiment_id: int,  
        exp_result_info: ExperimentResultsInput,
        where: str
    ) -> ResponseModel:
    """
    Edit experiment-specific results where where_clause = true.

    Args:
        db (db_conn): The database connection object.
        request_id (int): The ID of the request made. 
        experiment_id (int): The ID of the experiment the data is from.
        exp_result_info (List[ExperimentResultsInput]): Entries.
        where (str): the filter query.
    """
    return experiment_service.edit_experiment_result(db, request_id, experiment_id, exp_result_info, where)

@experiment_router.delete(
    path = "/delete/{experiment_id}",
    status_code = status.HTTP_200_OK,
    response_model = ResponseModel
)
def delete_experiment_result( 
        db: db_conn, 
        request_id: str,  
        experiment_id: int,
        where: str
    ) -> ResponseModel:
    """
    Deletes entries where where_clause = true.

    Args:
        db (db_conn): The database connection object.
        request_id (int): The ID of the request made. 
        experiment_id (int): The ID of the experiment the data is from.
        where (str): the filter query.
    """ 
    return experiment_service.delete_experiment_result(db, request_id, experiment_id, where)






