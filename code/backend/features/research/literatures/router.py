# features/research/literatures/router.py
# API routes (FastAPI router) for the 'research/literatures' feature.
# A DOI contains slashes, so it is passed as the doi query parameter instead of a path segment.

# Importing the necessary modules
from fastapi import APIRouter, Body, Query, status
from typing import Annotated, List, Optional

# Importing from local modules
from core.logging import Logger
from core.requesthelper import RequestIDGenerator
from core.response_model import ResponseModel
from database.researchinfo.connection import RelationalDatabaseConnection
from features.research.literatures.interfaces import LiteratureInterface
from features.research.literatures.services import LiteratureServices
from features.research.literatures.schema.input import InputLiteratureDetails, AuthorDetails
from features.research.literatures.schema.response import LiteratureResponse, AuthorResponse, WorkResponse

# Creating a router
literatures_router = APIRouter(prefix = "/research", tags = ["Literature"])

# Creating a logger for the application
literatures_logger = Logger("literatures_logger").initialize_logger()

# Setting a literature service instance
literatures_service: LiteratureInterface = LiteratureServices()
assert isinstance(literatures_service, LiteratureInterface)

# Storing the database connection and request ID dependency
db_conn = RelationalDatabaseConnection().db_connection
req_id = RequestIDGenerator().request_id

Limit = Annotated[int, Query(ge = 1, le = 100)]
Offset = Annotated[int, Query(ge = 0)]

@literatures_router.post(
    path = "/literature/add",
    status_code = status.HTTP_201_CREATED,
    response_model = ResponseModel[WorkResponse]
)
def create_literature(db: db_conn,
                      request_id: req_id,
                      inputinfo: InputLiteratureDetails,
                      authors: Annotated[List[AuthorDetails], Body()] = []
                      ):
    """
    Creates a new literature entry in the database.

    Args:
        db (Connection): The database connection object.
        request_id (req_id): The ID of the request made.
        inputinfo (InputLiteratureDetails): The literature input details.
        authors (List[AuthorDetails]): Authors input details.
    """
    literatures_logger.info("POST /research/literature/add [{}] - Literature creation requested".format(request_id))
    return literatures_service.create_literature(db, request_id, inputinfo, authors)

@literatures_router.put(
    path = "/literature/update",
    status_code = status.HTTP_200_OK,
    response_model = ResponseModel[WorkResponse]
)
def update_literature(db: db_conn,
                      request_id: req_id,
                      doi: str,
                      inputinfo: InputLiteratureDetails,
                      authors: Annotated[List[AuthorDetails], Body()] = []
                      ):
    """
    Validates input and updates a literature entry in the database.

    Args:
        db (Connection): The database connection object.
        request_id (req_id): The ID of the request made.
        doi (str): ID of the literature entry to be updated.
        inputinfo (InputLiteratureDetails): The literature data to be saved.
        authors (List[AuthorDetails]): Authors to add to the entry.
    """
    literatures_logger.info("PUT /research/literature/update [{}] - Literature update requested".format(request_id))
    return literatures_service.update_literature(db, request_id, doi, inputinfo, authors)

@literatures_router.put(
    path = "/authors/update",
    status_code = status.HTTP_200_OK,
    response_model = ResponseModel[AuthorResponse]
)
def update_authors(db: db_conn,
                   request_id: req_id,
                   author_id: int,
                   inputinfo: AuthorDetails
                   ):
    """
    Validates input and updates a author entry in the database.

    Args:
        db (Connection): The database connection object.
        request_id (req_id): The ID of the request made.
        author_id (int): ID of the author entry to be updated.
        inputinfo (AuthorDetails): The author data to be updated.
    """
    literatures_logger.info("PUT /research/authors/update [{}] - Author update requested".format(request_id))
    return literatures_service.update_authors(db, request_id, author_id, inputinfo)

@literatures_router.delete(
    path = "/literature/remove",
    status_code = status.HTTP_200_OK,
    response_model = ResponseModel[LiteratureResponse]
)
def delete_literature(db: db_conn, request_id: req_id, doi: str):
    """
    Validates input and deletes a specific literature entry from the database.

    Args:
        db (Connection): The database connection object.
        request_id (req_id): The ID of the request made.
        doi (str): doi (digital object identifier) is given to most written media. Serving as p-key.
    """
    literatures_logger.info("DELETE /research/literature/remove [{}] - Literature deletion requested".format(request_id))
    return literatures_service.delete_literature(db, request_id, doi)

@literatures_router.delete(
    path = "/authors/remove",
    status_code = status.HTTP_200_OK,
    response_model = ResponseModel[AuthorResponse]
)
def delete_author(db: db_conn, request_id: req_id, author_id: int):
    """
    Deletes a specific author entry from the database.

    Args:
        db (Connection): The database connection object.
        request_id (req_id): The ID of the request made.
        author_id (int): relevant author.
    """
    literatures_logger.info("DELETE /research/authors/remove [{}] - Author deletion requested".format(request_id))
    return literatures_service.delete_author(db, request_id, author_id)

@literatures_router.get(
    path = "/literature/view",
    status_code = status.HTTP_200_OK,
    response_model = ResponseModel[WorkResponse]
)
def get_work(db: db_conn, request_id: req_id, doi: str):
    """
    Retrieves a specific literature entry from the database.

    Args:
        db (Connection): The database connection object.
        request_id (req_id): The ID of the request made.
        doi (str): doi (digital object identifier) is given to most written media. Serving as p-key.
    """
    return literatures_service.get_work(db, request_id, doi)

@literatures_router.get(
    path = "/literature/view/project/{research_project_id}",
    status_code = status.HTTP_200_OK,
    response_model = ResponseModel[List[WorkResponse]]
)
def list_all_project_literature(db: db_conn, request_id: req_id, research_project_id: int, limit: Limit = 15, offset: Offset = 0):
    """
    Lists all literature entries associated with a given research project.

    Args:
        db (Connection): The database connection object.
        request_id (req_id): The ID of the request made.
        research_project_id (int): relevant project.
    """
    return literatures_service.list_all_project_literature(db, request_id, research_project_id, offset, limit)

@literatures_router.get(
    path = "/literature/view/deliverable/{deliverable_id}",
    status_code = status.HTTP_200_OK,
    response_model = ResponseModel[List[WorkResponse]]
)
def list_deliverable_literature(db: db_conn, request_id: req_id, deliverable_id: int, limit: Limit = 15, offset: Offset = 0):
    """
    Lists all literature entries associated with a given deliverable.

    Args:
        db (Connection): The database connection object.
        request_id (req_id): The ID of the request made.
        deliverable_id (int): relevant deliverable.
    """
    return literatures_service.list_deliverable_literature(db, request_id, deliverable_id, offset, limit)

@literatures_router.get(
    path = "/literature/view/author/{author_id}",
    status_code = status.HTTP_200_OK,
    response_model = ResponseModel[List[WorkResponse]]
)
def search_all_literature_by_author(db: db_conn, request_id: req_id, author_id: int, limit: Limit = 15, offset: Offset = 0):
    """
    Searches for literature entries (database-wide) based on author.

    Args:
        db (Connection): The database connection object.
        request_id (req_id): The ID of the request made.
        author_id (int): relevant author.
    """
    return literatures_service.search_all_literature_by_author(db, request_id, author_id, offset, limit)

@literatures_router.get(
    path = "/authors/view/name",
    status_code = status.HTTP_200_OK,
    response_model = ResponseModel[List[AuthorResponse]]
)
def find_author(db: db_conn, request_id: req_id, fn: Optional[str] = None, ln: Optional[str] = None, limit: Limit = 15, offset: Offset = 0):
    """
    Find author by name.

    Args:
        db (Connection): The database connection object.
        request_id (req_id): The ID of the request made.
        fn (Optional[str]): relevant author first name, middle name or initial, and or suffix.
        ln (Optional[str]): relevant author last name(s).
    """
    return literatures_service.find_author(db, request_id, fn, ln, offset, limit)

@literatures_router.post(
    path = "/attribution/add",
    status_code = status.HTTP_201_CREATED,
    response_model = ResponseModel
)
def new_attribution(db: db_conn, request_id: req_id, doi: str, author: int):
    """
    Add new attribution

    Args:
        db (Connection): The database connection object.
        request_id (req_id): The ID of the request made.
        doi (str): relevant literature.
        author (int): relevant author.
    """
    literatures_logger.info("POST /research/attribution/add [{}] - Attribution requested".format(request_id))
    return literatures_service.new_attribution(db, request_id, doi, author)

@literatures_router.delete(
    path = "/attribution/remove",
    status_code = status.HTTP_200_OK,
    response_model = ResponseModel
)
def remove_attribution(db: db_conn, request_id: req_id, doi: str, author: int):
    """
    Remove an attribution

    Args:
        db (Connection): The database connection object.
        request_id (req_id): The ID of the request made.
        doi (str): relevant literature.
        author (int): relevant author.
    """
    literatures_logger.info("DELETE /research/attribution/remove [{}] - Attribution removal requested".format(request_id))
    return literatures_service.remove_attribution(db, request_id, doi, author)
