"""
/features/research/experiments/interfaces.py

Implements the interface for the experiments feature
"""

# Importing the necessary modules 
from fastapi import UploadFile, File
from pymysql.connections import Connection
from typing import Protocol, runtime_checkable, List


# Importing from local modules
from core.response_model import ResponseModel
from features.users.schema.input import UserInformation
from features.research.experiments.schema.input import ExperimentInput, ExperimentResultsInput
from features.research.experiments.schema.response import ExperimentResponse, ExperimentResultsResponse, ExperimentQueryResponse


@runtime_checkable
class ExperimentInterface(Protocol):

    @property
    def purpose(self) -> str:
        """
        Identifies the purpose of the service implementing this interface.
        """
        ...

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
            request_id (int): The ID of the request made. 
            experiment_info (ExperimentInput): New values to be set.
            user_info (UserInformation): Information to be passed along.
        """

    def get_experimentdetails(
            self, 
            db: Connection,
            request_id: str,  
            experiment_id: int) -> ResponseModel[ExperimentResponse]:
        """
        Return experiment details.

        Args:
            db (Connection): The database connection object.
            request_id (int): The ID of the request made. 
            experiment_id (int): The identifier of the relevant experiment.
        """

    def update_experimentdetails(
            self, 
            db: Connection, 
            experiment_id: int, 
            experiment_info: ExperimentInput) -> ResponseModel[ExperimentResponse]:
        """
        Validate input and edit experiment details entry.

        Args:
            db (Connection): The database connection object.
            request_id (int): The ID of the request made. 
            experiment_id (int): The identifier of the relevant experiment.  
            experiment_info (ExperimentInput): New values to be set.
        """

    def delete_experimentdetails(
            self, 
            db: Connection, 
            request_id: str,
            experiment_id: int
        ) -> ResponseModel[ExperimentResponse]:
        """
        Delete experiment entry.

        Args:
            db (Connection): The database connection object.
            request_id (int): The ID of the request made.
            experiment_id (int): The identifier of the relevant experiment.   
        """

    def list_deliverable_experiments(self, 
        db: Connection,
        request_id: str,
        deliverable_id: int,
        skip: int = 0, 
        limit: int = 15) -> ResponseModel[List[ExperimentResponse]]:
        """
        List all experiments within a deliverable.

        Args:
            db (Connection): The database connection object.
            request_id (int): The ID of the request made.
            deliverable_id (int): The identifier of the relevant deliverable.   
        """

    def list_project_experiments(self, 
                db: Connection,
                request_id: str,
                project_id: int,
                skip: int = 0, 
                limit: int = 15) -> ResponseModel[List[ExperimentResponse]]:
        """
        List all experiments within a project.

        Args:
            db (Connection): The database connection object.
            request_id (int): The ID of the request made.
            project_id (int): The identifier of the relevant project.   
        """

    def create_experiment_results(
            self, 
            db: Connection, 
            request_id: str,  
            exp_result_info: ExperimentResultsInput
        ) -> ResponseModel[ExperimentResultsResponse]:
        """
        Add a new result.
        
        Args:
            db (Connection): The database connection object.
            request_id (int): The ID of the request made. 
            exp_result_info (List[ExperimentResultsInput]): Entries.
        """

    def edit_experiment_result(
            self, 
            db: Connection,
            request_id: str,   
            experiment_id: int,
            exp_result_info: ExperimentResultsInput,
            where: str
        ) -> ResponseModel:
        """
        Edit experiment-specific results where where_clause = true.

        Args:
            db (Connection): The database connection object.
            request_id (int): The ID of the request made. 
            experiment_id (int): The ID of the experiment the data is from.
            exp_result_info (List[ExperimentResultsInput]): Entries.
            where (str): the filter query.
        """

    def delete_experiment_result(
            self, 
            db: Connection, 
            request_id: str,  
            experiment_id: int,
            where: str
        ) -> ResponseModel:
        """
        Deletes entries where where_clause = true.

        Args:
            db (Connection): The database connection object.
            request_id (int): The ID of the request made. 
            experiment_id (int): The ID of the experiment the data is from.
            where (str): the filter query.
        """ 

    ########################
    def import_experiment_results(
            self, 
            db: Connection, 
            experiment_id: int, 
            file: UploadFile = File(...)
        ) -> ResponseModel:
        """
        Mass-updates experiment results from a file.

         Args:
                   db (Connection): The database connection object.
                    request_id (int): The ID of the request made.   
        """

    

    def query_result_data(self, db: Connection, experiment_id: int, query: str, skip: int = 0, limit: int = 15) -> ResponseModel[List[ExperimentQueryResponse]]:
        """
        Run queries on all result_data in given experiment. 

        Args:
                   db (Connection): The database connection object.
                    request_id (int): The ID of the request made.        
        """    