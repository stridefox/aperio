"""
/features/research/experiments/interfaces.py

Implements the interface for the experiments feature
"""

# Importing the necessary modules
from pymysql.connections import Connection
from typing import Protocol, runtime_checkable, List


# Importing from local modules
from core.response_model import ResponseModel
from features.auth.schema.input import UserInformation
from features.research.experiments.schema.input import ExperimentInput, ExperimentResultsInput
from features.research.experiments.schema.response import ExperimentResponse, ExperimentResultsResponse


@runtime_checkable
class ExperimentInterface(Protocol):
    @property
    def purpose(self) -> str:
        """
        Identifies the purpose of the service implementing this interface.
        """
        ...

    def create_experimentdetails(self, db: Connection, request_id: str, experiment_info: ExperimentInput,
                                 user_info: UserInformation) -> ResponseModel[ExperimentResponse]:
        """
        Validate input and create experiment entry.

        Args:
            db (Connection): The database connection object.
            request_id (str): The ID of the request made.
            experiment_info (ExperimentInput): New values to be set.
            user_info (UserInformation): The logged-in user creating the experiment.
        """

    def get_experimentdetails(self, db: Connection, request_id: str, experiment_id: int) -> ResponseModel[ExperimentResponse]:
        """
        Return experiment details.

        Args:
            db (Connection): The database connection object.
            request_id (str): The ID of the request made.
            experiment_id (int): The identifier of the relevant experiment.
        """

    def update_experimentdetails(self, db: Connection, request_id: str, experiment_id: int,
                                 experiment_info: ExperimentInput) -> ResponseModel[ExperimentResponse]:
        """
        Validate input and edit experiment details entry.

        Args:
            db (Connection): The database connection object.
            request_id (str): The ID of the request made.
            experiment_id (int): The identifier of the relevant experiment.
            experiment_info (ExperimentInput): New values to be set.
        """

    def delete_experimentdetails(self, db: Connection, request_id: str, experiment_id: int) -> ResponseModel[ExperimentResponse]:
        """
        Delete experiment entry and its results.

        Args:
            db (Connection): The database connection object.
            request_id (str): The ID of the request made.
            experiment_id (int): The identifier of the relevant experiment.
        """

    def list_deliverable_experiments(self, db: Connection, request_id: str, deliverable_id: int,
                                     skip: int = 0, limit: int = 15) -> ResponseModel[List[ExperimentResponse]]:
        """
        List all experiments within a deliverable.

        Args:
            db (Connection): The database connection object.
            request_id (str): The ID of the request made.
            deliverable_id (int): The identifier of the relevant deliverable.
            skip (int): Experiments to skip.
            limit (int): Most experiments to return.
        """

    def list_project_experiments(self, db: Connection, request_id: str, project_id: int,
                                 skip: int = 0, limit: int = 15) -> ResponseModel[List[ExperimentResponse]]:
        """
        List all experiments within a project.

        Args:
            db (Connection): The database connection object.
            request_id (str): The ID of the request made.
            project_id (int): The identifier of the relevant project.
            skip (int): Experiments to skip.
            limit (int): Most experiments to return.
        """

    def create_experiment_results(self, db: Connection, request_id: str, experiment_id: int,
                                  exp_result_info: ExperimentResultsInput) -> ResponseModel[ExperimentResultsResponse]:
        """
        Add a new result.

        Args:
            db (Connection): The database connection object.
            request_id (str): The ID of the request made.
            experiment_id (int): The experiment the result belongs to.
            exp_result_info (ExperimentResultsInput): Entry.
        """

    def edit_experiment_result(self, db: Connection, request_id: str, result_id: int,
                               exp_result_info: ExperimentResultsInput) -> ResponseModel[ExperimentResultsResponse]:
        """
        Edit one experiment result.

        Args:
            db (Connection): The database connection object.
            request_id (str): The ID of the request made.
            result_id (int): The ID of the result to edit.
            exp_result_info (ExperimentResultsInput): New values to be set.
        """

    def delete_experiment_result(self, db: Connection, request_id: str, result_id: int) -> ResponseModel[ExperimentResultsResponse]:
        """
        Deletes one experiment result.

        Args:
            db (Connection): The database connection object.
            request_id (str): The ID of the request made.
            result_id (int): The ID of the result to delete.
        """

    def list_experiment_results(self, db: Connection, request_id: str, experiment_id: int,
                                skip: int = 0, limit: int = 15) -> ResponseModel[List[ExperimentResultsResponse]]:
        """
        Lists an experiment's results.

        Args:
            db (Connection): The database connection object.
            request_id (str): The ID of the request made.
            experiment_id (int): The experiment whose results are listed.
            skip (int): Results to skip.
            limit (int): Most results to return.
        """
