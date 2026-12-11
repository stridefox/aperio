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

    def create_experiment(
        self, 
        db: Connection, 
        experiment_info: ExperimentInput) -> ResponseModel[ExperimentResponse]:
        """
        Validate input and create experiment entry.

        Args:
            db (Connection): The database connection object.
            experiment_id (int): The identifier of the relevant experiment.
            deliverable_id (int): The unique identifier of the relevant deliverable.
            experiment_title (str): Title of the experiments.
            experiment_desc (str): Description
            experiment_method (str): Method explained.
        """

    def get_experiment(
            self, 
            db: Connection, 
            experiment_id: int) -> ResponseModel[ExperimentResponse]:
        """
        Return experiment details.

        Args:
            db (Connection): The database connection object.
            experiment_id (int): The identifier of the relevant experiment.
        """

    def update_experiment(
            self, 
            db: Connection, 
            experiment_id: int, 
            experiment_info: ExperimentInput) -> ResponseModel[ExperimentResponse]:
        """
        Validate input and edit experiment details entry.

        Args:
            db (Connection): The database connection object.
            experiment_id (int): The identifier of the relevant experiment.
            column_name (str): Column to change
            new_value (Any): New value          
        """

    def delete_experiment(
            self, 
            db: Connection, 
            experiment_id: int
        ) -> ResponseModel[ExperimentResponse]:
        """
        Delete experiment entry.

        Args:
            db (Connection): The database connection object.
            experiment_id (int): The identifier of the relevant experiment.
        """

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
            experiment_id (int): The identifier of the relevant experiment.
            file (UploadFile): file with values.        
        """

    def create_experiment_results(
            self, 
            db: Connection, 
            experiment_id: int, 
            exp_result_info: List[ExperimentResultsInput]
        ) -> ResponseModel:
        """
        Add a new result.

        Args:
            db (Connection): The database connection object.
            experiment_id (int): The identifier of the relevant experiment.
            research_data (dict): A dictionary containing the data. Validation of the data should be performed in this method.    
        """

    def edit_experiment_result(
            self, 
            db: Connection, 
            exp_result_info: ExperimentResultsInput
        ) -> ResponseModel[ExperimentResultsResponse]:
        """
        Edit experiment-specific results where where_clause = true.

        Args:
            db (Connection): The database connection object.
            experiment_id (int): The identifier of the relevant experiment.
            column_name (str): Column to change
            new_value (Any): New value     
            where_clause (str):
        """

    def delete_experiment_result(
            self, 
            db: Connection, 
            experiment_id: int
        ) -> ResponseModel[ExperimentResultsResponse]:
        """
        Deletes entries where where_clause = true.

        Args:
            db (Connection): The database connection object.
            experiment_id (int): The identifier of the relevant experiment.
            where_clause (str): Predicate.
        """ 

    def query_result_data(self, db: Connection, experiment_id: int, query: str) -> ResponseModel[ExperimentQueryResponse]:
        """
        Run queries on all result_data in given experiment. 

        Args:
            db (Connection): The database connection object.
            query (str): SQL query        
        """    