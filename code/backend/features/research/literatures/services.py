"""
features/research/literatures/services.py
# Business logic for the 'research/literatures' feature. Called by the router.
"""

# Importing the necessary modules
from fastapi import status
from pymysql.connections import Connection
from typing import List, Optional
from urllib.parse import urlencode
# Importing from local modules
from core.response_model import ResponseModel, APIResponse
from core.logging import Logger
from database.query_executor import QueryExecutor
from features.research.literatures.query import LiteratureQuery
from features.research.literatures.exceptions import (
    AttributionExists, AttributionNotFound, AuthorNotFound, DeliverableNotFound, LiteratureNotFound, NoAuthorName
)
from features.research.literatures.schema.input import InputLiteratureDetails, AuthorDetails
from features.research.literatures.schema.response import LiteratureResponse, AuthorResponse, WorkResponse
from features.research.literatures.interfaces import LiteratureInterface

class LiteratureServices(LiteratureInterface):
    queryagent = QueryExecutor()
    literature_query = LiteratureQuery()
    res_service_logger = Logger("res_service_logger").initialize_logger()

    @property
    def purpose(self) -> str:
        return "Manage requests related to literature and its authors."

    def _ok(self, request_id: str, message: str, data = None, code: int = status.HTTP_200_OK, next_url: Optional[str] = None):
        return ResponseModel(
            server_status_code = code,
            request_id = request_id,
            api_url = next_url,
            api_data = APIResponse(
                api_status_code = code * 100,
                api_status_message = message,
                data = data
            )
        ).to_json_response()

    def _page(self, db: Connection, query: str, params: tuple, limit: int, skip: int, base_path: str):
        """
        Runs a paged list query, fetching one extra row to tell whether another page follows.
        Returns the rows of this page and the next page's URL, or None on the last page.
        """
        rows = self.queryagent.execute_query(
            db_connection = db,
            query = query,
            params = params + (limit + 1, skip),
            return_single = False
        ) or []
        next_url = None
        if len(rows) > limit:
            separator = "&" if "?" in base_path else "?"
            next_url = "{}{}limit={}&offset={}".format(base_path, separator, limit, skip + limit)
        return rows[:limit], next_url

    def _get_literature(self, db: Connection, doi: str, request_id: str) -> dict:
        literature = self.queryagent.execute_query(
            db_connection = db,
            query = self.literature_query.GETLITENTRY,
            params = (doi,)
        )
        if not literature:
            raise LiteratureNotFound(request_id = request_id)
        return literature

    def _get_author(self, db: Connection, author_id: int, request_id: str) -> dict:
        author = self.queryagent.execute_query(
            db_connection = db,
            query = self.literature_query.AUTHOREXISTS,
            params = (author_id,)
        )
        if not author:
            raise AuthorNotFound(request_id = request_id)
        return author

    def _check_deliverable(self, db: Connection, deliverable_id: int, request_id: str):
        if not self.queryagent.execute_query(
            db_connection = db,
            query = self.literature_query.DELIVERABLEEXISTS,
            params = (deliverable_id,)
        ):
            raise DeliverableNotFound(request_id = request_id)

    def _attribute(self, db: Connection, doi: str, authors: List[AuthorDetails]):
        # handle_attribution reuses an author with the same name and profession, or adds a new one
        for author in authors:
            self.queryagent.execute_query(
                db_connection = db,
                query = self.literature_query.HANDLEATTRIBUTION,
                params = (doi, author.author_first, author.author_last, author.profession)
            )

    def _work(self, db: Connection, doi: str) -> WorkResponse:
        return WorkResponse(**self.queryagent.execute_query(
            db_connection = db,
            query = self.literature_query.GETWORKINFO,
            params = (doi,)
        ))

    def create_literature(self, db: Connection,
                          request_id: str,
                          inputinfo: InputLiteratureDetails,
                          authors: List[AuthorDetails],
                          ) -> ResponseModel[WorkResponse]:
        """
        Creates a new literature entry in the database, with its authors.

        Args:
            db (Connection): The database connection object.
            request_id (str): The ID of the request made.
            inputinfo (InputLiteratureDetails): The literature input details.
            authors (List[AuthorDetails]): Authors of the work.
        """
        self.res_service_logger.info("Adding a new literature entry [{}]".format(request_id))
        self._check_deliverable(db, inputinfo.deliverable_id, request_id)

        # The entry and its attributions are saved together or not at all
        db.begin()
        try:
            self.queryagent.execute_query(
                db_connection = db,
                query = self.literature_query.CREATELITENTRY,
                params = (inputinfo.doi, inputinfo.title, inputinfo.source, inputinfo.deliverable_id)
            )
            self._attribute(db, inputinfo.doi, authors)
            db.commit()
        except Exception:
            db.rollback()
            raise

        self.res_service_logger.info("Literature entry created [{}]".format(request_id))
        return self._ok(request_id, "Literature entry created", self._work(db, inputinfo.doi), status.HTTP_201_CREATED)

    def update_literature(self, db: Connection,
                          request_id: str,
                          doi: str,
                          inputinfo: InputLiteratureDetails,
                          authors: List[AuthorDetails]
                          ) -> ResponseModel[WorkResponse]:
        """
        Validates input and updates a literature entry in the database.

        Args:
            db (Connection): The database connection object.
            request_id (str): The ID of the request made.
            doi (str): ID of the literature entry to be updated.
            inputinfo (InputLiteratureDetails): The literature data to be saved. Changing the DOI keeps its attributions.
            authors (List[AuthorDetails]): Authors to attribute in addition to the current ones.
        """
        self.res_service_logger.info("Updating a literature entry [{}]".format(request_id))
        self._get_literature(db, doi, request_id)
        self._check_deliverable(db, inputinfo.deliverable_id, request_id)

        db.begin()
        try:
            self.queryagent.execute_query(
                db_connection = db,
                query = self.literature_query.EDITLITENTRY,
                params = (inputinfo.doi, inputinfo.title, inputinfo.source, inputinfo.deliverable_id, doi)
            )
            self._attribute(db, inputinfo.doi, authors)
            db.commit()
        except Exception:
            db.rollback()
            raise

        self.res_service_logger.info("Literature entry updated successfully [{}]".format(request_id))
        return self._ok(request_id, "Literature entry updated successfully", self._work(db, inputinfo.doi))

    def update_authors(self, db: Connection,
                          request_id: str,
                          author_id: int,
                          inputinfo: AuthorDetails
                          ) -> ResponseModel[AuthorResponse]:
        """
        Validates input and updates a author entry in the database.

        Args:
            db (Connection): The database connection object.
            request_id (str): The ID of the request made.
            author_id (int): ID of the author entry to be updated.
            inputinfo (AuthorDetails): The author data to be saved.
        """
        self.res_service_logger.info("Updating an author entry [{}]".format(request_id))
        self._get_author(db, author_id, request_id)

        self.queryagent.execute_query(
            db_connection = db,
            query = self.literature_query.EDITAUTHORENTRY,
            params = (inputinfo.author_first, inputinfo.author_last, inputinfo.profession,
                      inputinfo.active_since, inputinfo.reference, author_id)
        )

        self.res_service_logger.info("Author updated successfully [{}]".format(request_id))
        return self._ok(request_id, "Author entry updated successfully",
                        AuthorResponse(**self._get_author(db, author_id, request_id)))

    def get_work(self, db: Connection, request_id: str, doi: str) -> ResponseModel[WorkResponse]:
        """
        Retrieves a specific literature entry work info from the database.

        Args:
            db (Connection): The database connection object.
            request_id (str): The ID of the request made.
            doi (str): doi (digital object identifier) is given to most written media. Serving as p-key.
        """
        self.res_service_logger.info("Fetching work details [{}]".format(request_id))
        self._get_literature(db, doi, request_id)
        return self._ok(request_id, "Fetch successful", self._work(db, doi))

    def delete_literature(self, db: Connection, request_id: str, doi: str) -> ResponseModel[LiteratureResponse]:
        """
        Validates input and deletes a specific literature entry from the database. Its attributions go with it.

        Args:
            db (Connection): The database connection object.
            request_id (str): The ID of the request made.
            doi (str): doi (digital object identifier) is given to most written media. Serving as p-key.
        """
        self.res_service_logger.info("Deleting a literature entry [{}]".format(request_id))
        literature = self._get_literature(db, doi, request_id)

        self.queryagent.execute_query(
            db_connection = db,
            query = self.literature_query.DELETELITENTRY,
            params = (doi,)
        )
        self.res_service_logger.info("Deletion successful [{}]".format(request_id))
        return self._ok(request_id, "Deletion successful", LiteratureResponse(**literature))

    def delete_author(self, db: Connection, request_id: str, author_id: int) -> ResponseModel[AuthorResponse]:
        """
        Deletes a specific author entry from the database. Their attributions go with them.

        Args:
            db (Connection): The database connection object.
            request_id (str): The ID of the request made.
            author_id (int): relevant author.
        """
        self.res_service_logger.info("Deleting author entry [{}]".format(request_id))
        author = self._get_author(db, author_id, request_id)

        self.queryagent.execute_query(
            db_connection = db,
            query = self.literature_query.DELETEAUTHORENTRY,
            params = (author_id,)
        )
        self.res_service_logger.info("Deletion successful [{}]".format(request_id))
        return self._ok(request_id, "Deletion successful", AuthorResponse(**author))

    def list_all_project_literature(self, db: Connection, request_id: str, research_project_id: int, skip: int = 0, limit: int = 15) -> ResponseModel[List[WorkResponse]]:
        """
        Lists all literature entries work info associated with a given research project.

        Args:
            db (Connection): The database connection object.
            request_id (str): The ID of the request made.
            research_project_id (int): relevant project.
            skip (int): Entries to skip.
            limit (int): Most entries to return.
        """
        self.res_service_logger.info("Fetching literature entries by project [{}]".format(request_id))
        rows, next_url = self._page(db, self.literature_query.GETWORKINFOBYPROJ, (research_project_id,), limit, skip,
                                    "/research/literature/view/project/{}".format(research_project_id))
        return self._ok(request_id, "Fetch successful", [WorkResponse(**row) for row in rows], next_url = next_url)

    def list_deliverable_literature(self, db: Connection, request_id: str, deliverable_id: int, skip: int = 0, limit: int = 15) -> ResponseModel[List[WorkResponse]]:
        """
        Lists all literature entries associated with a given deliverable.

        Args:
            db (Connection): The database connection object.
            request_id (str): The ID of the request made.
            deliverable_id (int): relevant deliverable.
            skip (int): Entries to skip.
            limit (int): Most entries to return.
        """
        self.res_service_logger.info("Fetching literature entries by deliverable [{}]".format(request_id))
        rows, next_url = self._page(db, self.literature_query.GETWORKINFOBYDELIVERABLE, (deliverable_id,), limit, skip,
                                    "/research/literature/view/deliverable/{}".format(deliverable_id))
        return self._ok(request_id, "Fetch successful", [WorkResponse(**row) for row in rows], next_url = next_url)

    def search_all_literature_by_author(self, db: Connection, request_id: str, author_id: int, skip: int = 0, limit: int = 15) -> ResponseModel[List[WorkResponse]]:
        """
        Searches for literature entries (database-wide) based on author.

        Args:
            db (Connection): The database connection object.
            request_id (str): The ID of the request made.
            author_id (int): relevant author.
            skip (int): Entries to skip.
            limit (int): Most entries to return.
        """
        self.res_service_logger.info("Fetching literature entries by author [{}]".format(request_id))
        self._get_author(db, author_id, request_id)
        rows, next_url = self._page(db, self.literature_query.GETWORKINFOBYAUTHOR, (author_id,), limit, skip,
                                    "/research/literature/view/author/{}".format(author_id))
        return self._ok(request_id, "Fetch successful", [WorkResponse(**row) for row in rows], next_url = next_url)

    def find_author(self, db: Connection, request_id: str, fn: Optional[str], ln: Optional[str], skip: int = 0, limit: int = 15) -> ResponseModel[List[AuthorResponse]]:
        """
        Find author by name. Each name given matches any name that starts with it.

        Args:
            db (Connection): The database connection object.
            request_id (str): The ID of the request made.
            fn (Optional[str]): relevant author first name, middle name or initial, and or suffix.
            ln (Optional[str]): relevant author last name(s).
            skip (int): Authors to skip.
            limit (int): Most authors to return.
        """
        self.res_service_logger.info("Finding author entries by name [{}]".format(request_id))
        fn = (fn or "").strip()
        ln = (ln or "").strip()
        escape = lambda name: name.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_") + "%"
        if fn and ln:
            query, params = self.literature_query.AUTHOR_BY_FULLNAME, (escape(fn), escape(ln))
        elif fn:
            query, params = self.literature_query.AUTHOR_BY_FIRSTNAME, (escape(fn),)
        elif ln:
            query, params = self.literature_query.AUTHOR_BY_LASTNAME, (escape(ln),)
        else:
            raise NoAuthorName(request_id = request_id)

        rows, next_url = self._page(db, query, params, limit, skip, "/research/authors/view/name?" + urlencode({"fn": fn, "ln": ln}))
        return self._ok(request_id, "Fetch successful", [AuthorResponse(**row) for row in rows], next_url = next_url)

    def new_attribution(self, db: Connection, request_id: str, doi: str, author: int) -> ResponseModel:
        """
        Add new attribution

        Args:
            db (Connection): The database connection object.
            request_id (str): The ID of the request made.
            doi (str): relevant literature.
            author (int): relevant author.
        """
        self.res_service_logger.info("Adding attribution [{}]".format(request_id))
        self._get_literature(db, doi, request_id)
        self._get_author(db, author, request_id)

        if self.queryagent.execute_query(
            db_connection = db,
            query = self.literature_query.ATTRIBUTIONEXISTS,
            params = (doi, author)
        ):
            raise AttributionExists(request_id = request_id)

        self.queryagent.execute_query(
            db_connection = db,
            query = self.literature_query.ADDATTRIBUTION,
            params = (author, doi)
        )
        self.res_service_logger.info("Create attribution success [{}]".format(request_id))
        return self._ok(request_id, "Add attribution successful", code = status.HTTP_201_CREATED)

    def remove_attribution(self, db: Connection, request_id: str, doi: str, author: int) -> ResponseModel:
        """
        Remove an attribution

        Args:
            db (Connection): The database connection object.
            request_id (str): The ID of the request made.
            doi (str): relevant literature.
            author (int): relevant author.
        """
        if not self.queryagent.execute_query(
            db_connection = db,
            query = self.literature_query.ATTRIBUTIONEXISTS,
            params = (doi, author)
        ):
            raise AttributionNotFound(request_id = request_id)

        self.queryagent.execute_query(
            db_connection = db,
            query = self.literature_query.REMOVEATTRIBUTION,
            params = (author, doi)
        )
        self.res_service_logger.info("Remove attribution success [{}]".format(request_id))
        return self._ok(request_id, "Remove attribution successful")
