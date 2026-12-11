# features/research/router.py
# API routes (FastAPI router) for the 'research' feature.

from fastapi import APIRouter, Query, Request, status
from typing import List

# Importing from local modules 
from core.logging import Logger
from core.requesthelper import RequestIDGenerator
from core.response_model import ResponseModel
from database.researchinfo.connection import RelationalDatabaseConnection
from features.research.interfaces import ResearchInterface
from features.research.services import ResearchService
from features.research.schema.input import ResearchProject, UserToProject
from features.research.schema.response import ResearchActResponse
from features.users.schema.response import UserResponse
from features.research.deliverables.router import deliverables_router
from features.research.literatures.router import literatures_router
from features.research.experiments.router import experiment_router


# Creating a router
research_router = APIRouter(prefix = "/research", tags = ["Research"])

# Creating a logger for the application 
res_logger = Logger("res_logger").initialize_logger()

# Setting a user service instance 
research_service: ResearchInterface = ResearchService()
assert isinstance(research_service, ResearchInterface)

# Storing the database connection and request ID dependency
db_conn = RelationalDatabaseConnection().db_connection
req_id = RequestIDGenerator().request_id

@research_router.post(
    path = "/add",
    status_code = status.HTTP_201_CREATED, 
    response_model = ResponseModel
)
def create_research_project(db: db_conn, request_id: req_id, project: ResearchProject):
        """
        Creates a new research project in the database.

        Args:
            db (db_conn): The database db_conn object.
            request_id (req_id): ID of the request. 
            project (ResearchProject): Project data
        """
        return research_service.create_research_project(db, request_id, project)

@research_router.get(
    path = "/research/view/{project_id}",
    status_code = status.HTTP_200_OK,
    response_model = ResponseModel[ResearchActResponse]
)
def get_research_project(db: db_conn, request_id: req_id, project_id: int):
    """
    Retrieves research project details from the database based on provided project_id.

    Args:
        db (db_conn): The database connection object.
        request_id (str): ID of the request. 
        project_id (int): Specific project to update.
    """
    return research_service.get_research_project(db, request_id, project_id)

@literatures_router.put(
    path = "/research/update", 
    status_code = status.HTTP_200_OK, 
    response_model = ResponseModel
)
def update_research_project(db: db_conn, request_id: req_id, project_id: int, project: ResearchProject) -> ResponseModel:
    """
    Updates an existing research project in the database.

    Args:
        db (Connection): The database connection object.
        request_id (str): ID of the request. 
        project_id (int): Specific project to update.
        project (ResearchProject): Project data 
    """
    return research_service.update_research_project(db, request_id, project_id, project)
    

@research_router.delete(
    path = "/research/remove",
    status_code = status.HTTP_200_OK,
    response_model = ResponseModel
)
def delete_research_project(db: db_conn , request_id: str, project_id: int) -> ResponseModel:    
    """
    Deletes a research project from the database based on provided project_id.

    Args:
        db (db_conn): The database connection object.
        request_id (str): ID of the request. 
        project_id (int): The unique identifier of the research project to delete.
    """
    return research_service.delete_research_project(db, request_id, project_id)
    
@research_router.post(
    path = "/add/{map.research_id}",
    status_code = status.HTTP_201_CREATED, 
    response_model = ResponseModel
)
def assign_user(db: db_conn, request_id: str, map: UserToProject):
    """
    Assign a project to a user.

    Args:
        db (db_conn): The database connection object.
        request_id (str): THe specific request id.
        map (UserToProject): mapping details.
    """
    return research_service.assign_user(db, request_id, map)

@research_router.delete(
    path = "/research/assignment/remove",
    status_code = status.HTTP_200_OK,
    response_model = ResponseModel
)
def deassign_user(db: db_conn, request_id: str, map: UserToProject):
    """
    Remove the assignment of a project from a user.
    
    Args:
        db (Connection): The database connection object.
        request_id (str): THe specific request id.
        map (UserToProject): mapping details.
    """
    return research_service.deassign_user(db, request_id, map)

@research_router.get(
    path = "/research/assignment/view/{project_id}",
    status_code = status.HTTP_200_OK,
    response_model = ResponseModel[List[UserResponse]]
)
def list_user(db: db_conn, project_id: int, request_id: str, skip: int = 0, limit: int = 15) -> ResponseModel[List[UserResponse]]:
    """
    List team of a project.

    Args:
        db (db_conn): The database connection object.
        request_id (str): The specific request id.
        project_id (int): research id
    """
    return research_service.list_user(db, project_id, request_id)

    

