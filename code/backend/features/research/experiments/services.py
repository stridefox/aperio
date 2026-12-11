# features/research/experiments/services.py
# Business logic for the 'research/experiments' feature. Called by the router.
from fastapi import status
from pymysql.connections import Connection
from typing import List, Optional

# Importing from local modules
from core.response_model import ResponseModel, APIResponse
from core.logging import Logger
from database.query_executor import QueryExecutor
from features.auth.schema.input import UserInformation
from features.research.experiments.exceptions import (
    DeliverableNotFound, DeliverableNotInProject, ExperimentNotFound, ProjectNotFound, ResultNotFound
)
from features.research.experiments.interfaces import ExperimentInterface
from features.research.experiments.query import ExperimentQuery
from features.research.experiments.schema.input import ExperimentInput, ExperimentResultsInput
from features.research.experiments.schema.response import ExperimentResponse, ExperimentResultsResponse

class ExperimentService(ExperimentInterface):
    queryagent = QueryExecutor()
    experiment_query = ExperimentQuery()
    res_service_logger = Logger("res_service_logger").initialize_logger()

    @property
    def purpose(self) -> str:
        return "Managing the experiments and their data."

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

    def _get_experiment(self, db: Connection, experiment_id: int, request_id: str) -> dict:
        experiment = self.queryagent.execute_query(
            db_connection = db,
            query = self.experiment_query.GET_EXP_DETAILS,
            params = (experiment_id,)
        )
        if not experiment:
            raise ExperimentNotFound(request_id = request_id)
        return experiment

    def _get_result(self, db: Connection, result_id: int, request_id: str) -> dict:
        result = self.queryagent.execute_query(
            db_connection = db,
            query = self.experiment_query.GET_RESULT,
            params = (result_id,)
        )
        if not result:
            raise ResultNotFound(request_id = request_id)
        return result

    def _check_deliverable(self, db: Connection, deliverable_id: int, research_id: int, request_id: str):
        deliverable = self.queryagent.execute_query(
            db_connection = db,
            query = self.experiment_query.DELIVERABLE_CHECK,
            params = (deliverable_id,)
        )
        if not deliverable:
            raise DeliverableNotFound(request_id = request_id)
        if deliverable["research_id"] != research_id:
            raise DeliverableNotInProject(request_id = request_id)

    def create_experimentdetails(
            self,
            db: Connection,
            request_id: str,
            experiment_info: ExperimentInput,
            user_info: UserInformation) -> ResponseModel[ExperimentResponse]:
        """
        Validate input and create experiment entry.

        Args:
            db (Connection): The database connection object.
            request_id (str): The ID of the request made.
            experiment_info (ExperimentInput): New values to be set.
            user_info (UserInformation): The logged-in user creating the experiment.
        """
        self.res_service_logger.info("Adding a new experiment entry [{}]".format(request_id))
        self._check_deliverable(db, experiment_info.deliverable_id, experiment_info.research_id, request_id)

        self.queryagent.execute_query(
            db_connection = db,
            query = self.experiment_query.CREATE_EXP_DETAILS,
            params = (
                experiment_info.research_id,
                experiment_info.deliverable_id,
                experiment_info.experiment_title,
                experiment_info.experiment_desc,
                experiment_info.experiment_method,
                user_info.user_id
            )
        )
        new_id = self.queryagent.execute_query(
            db_connection = db,
            query = self.experiment_query.GET_NEWEST_ID
        )["experiment_id"]

        self.res_service_logger.info("Experiment entry added successfully [{}]".format(request_id))
        return self._ok(request_id, "Experiment entry added successfully",
                        ExperimentResponse(**self._get_experiment(db, new_id, request_id)), status.HTTP_201_CREATED)

    def get_experimentdetails(
            self,
            db: Connection,
            request_id: str,
            experiment_id: int) -> ResponseModel[ExperimentResponse]:
        """
        Return experiment details.

        Args:
            db (Connection): The database connection object.
            request_id (str): The ID of the request made.
            experiment_id (int): The identifier of the relevant experiment.
        """
        self.res_service_logger.info("Fetching experiment entry [{}]".format(request_id))
        return self._ok(request_id, "Experiment entry read successfully",
                        ExperimentResponse(**self._get_experiment(db, experiment_id, request_id)))

    def update_experimentdetails(
            self,
            db: Connection,
            request_id: str,
            experiment_id: int,
            experiment_info: ExperimentInput) -> ResponseModel[ExperimentResponse]:
        """
        Validate input and edit experiment details entry. An experiment stays in its research project.

        Args:
            db (Connection): The database connection object.
            request_id (str): The ID of the request made.
            experiment_id (int): The identifier of the relevant experiment.
            experiment_info (ExperimentInput): New values to be set.
        """
        self.res_service_logger.info("Updating experiment entry [{}]".format(request_id))
        experiment = self._get_experiment(db, experiment_id, request_id)
        if experiment_info.research_id != experiment["research_id"]:
            raise DeliverableNotInProject("An experiment can't move to another research project", request_id = request_id)
        self._check_deliverable(db, experiment_info.deliverable_id, experiment["research_id"], request_id)

        self.queryagent.execute_query(
            db_connection = db,
            query = self.experiment_query.EDIT_EXP_DETAILS,
            params = (
                experiment_info.deliverable_id,
                experiment_info.experiment_title,
                experiment_info.experiment_desc,
                experiment_info.experiment_method,
                experiment_id
            )
        )

        self.res_service_logger.info("Experiment entry updated successfully [{}]".format(request_id))
        return self._ok(request_id, "Experiment entry updated successfully",
                        ExperimentResponse(**self._get_experiment(db, experiment_id, request_id)))

    def delete_experimentdetails(
            self,
            db: Connection,
            request_id: str,
            experiment_id: int
        ) -> ResponseModel[ExperimentResponse]:
        """
        Delete experiment entry and its results.

        Args:
            db (Connection): The database connection object.
            request_id (str): The ID of the request made.
            experiment_id (int): The identifier of the relevant experiment.
        """
        self.res_service_logger.info("Deleting experiment entry [{}]".format(request_id))
        experiment = self._get_experiment(db, experiment_id, request_id)

        self.queryagent.execute_query(
            db_connection = db,
            query = self.experiment_query.DELETE_EXP_DETAILS,
            params = (experiment_id,)
        )
        self.res_service_logger.info("Experiment entry deleted successfully [{}]".format(request_id))
        return self._ok(request_id, "Experiment entry deleted successfully", ExperimentResponse(**experiment))

    def list_deliverable_experiments(
            self,
            db: Connection,
            request_id: str,
            deliverable_id: int,
            skip: int = 0,
            limit: int = 15) -> ResponseModel[List[ExperimentResponse]]:
        """
        List all experiments within a deliverable.

        Args:
            db (Connection): The database connection object.
            request_id (str): The ID of the request made.
            deliverable_id (int): The identifier of the relevant deliverable.
            skip (int): Experiments to skip.
            limit (int): Most experiments to return.
        """
        self.res_service_logger.info("Fetching experiment by deliverable [{}]".format(request_id))
        if not self.queryagent.execute_query(
            db_connection = db,
            query = self.experiment_query.DELIVERABLE_CHECK,
            params = (deliverable_id,)
        ):
            raise DeliverableNotFound(request_id = request_id)

        rows, next_url = self._page(db, self.experiment_query.DELIVERABLE_EXPERIMENTS, (deliverable_id,), limit, skip,
                                    "/research.experiments/view/deliverable/{}".format(deliverable_id))
        return self._ok(request_id, "ExperimentDetails entries read successfully",
                        [ExperimentResponse(**row) for row in rows], next_url = next_url)

    def list_project_experiments(
            self,
            db: Connection,
            request_id: str,
            project_id: int,
            skip: int = 0,
            limit: int = 15) -> ResponseModel[List[ExperimentResponse]]:
        """
        List all experiments within a project.

        Args:
            db (Connection): The database connection object.
            request_id (str): The ID of the request made.
            project_id (int): The identifier of the relevant project.
            skip (int): Experiments to skip.
            limit (int): Most experiments to return.
        """
        self.res_service_logger.info("Fetching experiment by project [{}]".format(request_id))
        if not self.queryagent.execute_query(
            db_connection = db,
            query = self.experiment_query.PROJECT_CHECK,
            params = (project_id,)
        ):
            raise ProjectNotFound(request_id = request_id)

        rows, next_url = self._page(db, self.experiment_query.PROJECT_EXPERIMENTS, (project_id,), limit, skip,
                                    "/research.experiments/view/research/{}".format(project_id))
        return self._ok(request_id, "ExperimentDetails entries read successfully",
                        [ExperimentResponse(**row) for row in rows], next_url = next_url)

    def create_experiment_results(
            self,
            db: Connection,
            request_id: str,
            experiment_id: int,
            exp_result_info: ExperimentResultsInput
        ) -> ResponseModel[ExperimentResultsResponse]:
        """
        Add a new result.

        Args:
            db (Connection): The database connection object.
            request_id (str): The ID of the request made.
            experiment_id (int): The experiment the result belongs to.
            exp_result_info (ExperimentResultsInput): Entry.
        """
        self.res_service_logger.info("Inserting experiment result [{}]".format(request_id))
        experiment = self._get_experiment(db, experiment_id, request_id)

        self.queryagent.execute_query(
            db_connection = db,
            query = self.experiment_query.ADD_RESULT_ENTRY,
            params = (experiment_id, experiment["research_id"], exp_result_info.result_value,
                      exp_result_info.metric, exp_result_info.result_desc)
        )
        new_entry = self.queryagent.execute_query(
            db_connection = db,
            query = self.experiment_query.GET_NEWEST_RESULT
        )
        self.res_service_logger.info("Experiment result entry added successfully [{}]".format(request_id))
        return self._ok(request_id, "Experiment result entry added successfully",
                        ExperimentResultsResponse(**new_entry), status.HTTP_201_CREATED)

    def edit_experiment_result(
            self,
            db: Connection,
            request_id: str,
            result_id: int,
            exp_result_info: ExperimentResultsInput
        ) -> ResponseModel[ExperimentResultsResponse]:
        """
        Edit one experiment result.

        Args:
            db (Connection): The database connection object.
            request_id (str): The ID of the request made.
            result_id (int): The ID of the result to edit.
            exp_result_info (ExperimentResultsInput): New values to be set.
        """
        self.res_service_logger.info("Updating experiment result [{}]".format(request_id))
        self._get_result(db, result_id, request_id)

        self.queryagent.execute_query(
            db_connection = db,
            query = self.experiment_query.EDIT_RESULT_ENTRY,
            params = (exp_result_info.result_value, exp_result_info.metric, exp_result_info.result_desc, result_id)
        )
        self.res_service_logger.info("Experiment result entry updated successfully [{}]".format(request_id))
        return self._ok(request_id, "Experiment result entry updated successfully",
                        ExperimentResultsResponse(**self._get_result(db, result_id, request_id)))

    def delete_experiment_result(
            self,
            db: Connection,
            request_id: str,
            result_id: int
        ) -> ResponseModel[ExperimentResultsResponse]:
        """
        Deletes one experiment result.

        Args:
            db (Connection): The database connection object.
            request_id (str): The ID of the request made.
            result_id (int): The ID of the result to delete.
        """
        self.res_service_logger.info("Deleting experiment result [{}]".format(request_id))
        result = self._get_result(db, result_id, request_id)

        self.queryagent.execute_query(
            db_connection = db,
            query = self.experiment_query.REMOVE_RESULT_ENTRY,
            params = (result_id,)
        )
        self.res_service_logger.info("Experiment result entry deleted successfully [{}]".format(request_id))
        return self._ok(request_id, "Experiment result entry deleted successfully", ExperimentResultsResponse(**result))

    def list_experiment_results(
            self,
            db: Connection,
            request_id: str,
            experiment_id: int,
            skip: int = 0,
            limit: int = 15
        ) -> ResponseModel[List[ExperimentResultsResponse]]:
        """
        Lists an experiment's results.

        Args:
            db (Connection): The database connection object.
            request_id (str): The ID of the request made.
            experiment_id (int): The experiment whose results are listed.
            skip (int): Results to skip.
            limit (int): Most results to return.
        """
        self.res_service_logger.info("Fetching experiment results [{}]".format(request_id))
        self._get_experiment(db, experiment_id, request_id)

        rows, next_url = self._page(db, self.experiment_query.LIST_RESULTS, (experiment_id,), limit, skip,
                                    "/research.experiments/results/view/{}".format(experiment_id))
        return self._ok(request_id, "Experiment results read successfully",
                        [ExperimentResultsResponse(**row) for row in rows], next_url = next_url)
