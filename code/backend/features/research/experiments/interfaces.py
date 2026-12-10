# features/research/experiments/interfaces.py
# Interfaces / abstract base classes for the 'research/experiments' feature.



from pymysql.connections import Connection
from typing import Protocol, runtime_checkable, Any
from fastapi import UploadFile
from core.response_model import ResponseModel
from features.research.experiments.schema.response import ExperimentResponse, ExperimentQueryResponse


@runtime_checkable
class ExperimentInterface(Protocol):

    @property
    def purpose(self) -> str:
        """
        Identifies the purpose of the service implementing this interface.
        """
        ...

    def create_experiment(self, db: Connection, research_id: int, deliverable_id: int, experiment_title: str, experiment_desc: str, experiment_method: str) -> ResponseModel:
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

    def get_experiment(self, db: Connection, experiment_id: int) -> ResponseModel[ExperimentResponse]:
        """
        Return experiment details.

        Args:
            db (Connection): The database connection object.
            experiment_id (int): The identifier of the relevant experiment.

        """

    def update_experiment(self, db: Connection, experiment_id: int, column_name: str, new_value: Any) -> ResponseModel:
        """
        Validate input and edit experiment details entry.

        Args:
            db (Connection): The database connection object.
            experiment_id (int): The identifier of the relevant experiment.
            column_name (str): Column to change
            new_value (Any): New value          
        """

    def delete_experiment(self, db: Connection, experiment_id: int) -> ResponseModel:
        """
        Delete experiment entry.


        Args:
            db (Connection): The database connection object.
            experiment_id (int): The identifier of the relevant experiment.
        """

    def import_experiment_results(self, db: Connection, experiment_id: int, file: UploadFile) -> ResponseModel:
        """
        Mass-updates experiment results from a file.

        Args:
            db (Connection): The database connection object.
            experiment_id (int): The identifier of the relevant experiment.
            file (UploadFile): file with values.        
        """

    def create_new_experiment_result(self, db: Connection, experiment_id: int, input_data: dict) -> ResponseModel:
        """
        Add a new result.

        Args:
            db (Connection): The database connection object.
            experiment_id (int): The identifier of the relevant experiment.
            research_data (dict): A dictionary containing the data. Validation of the data should be performed in this method. 
           
        """

    def edit_experiment_result(self, db: Connection, experiment_id: int, column_name: str, new_value: Any, where: str) -> ResponseModel:
        """
        Edit experiment-specific results where where_clause = true.

        Args:
            db (Connection): The database connection object.
            experiment_id (int): The identifier of the relevant experiment.
            column_name (str): Column to change
            new_value (Any): New value     
            where_clause (str):
        """

    def delete_experiment_result(self, db: Connection, experiment_id: int, where: str) -> ResponseModel[ExperimentQueryResponse]:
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
    
    def query_all_data(self, db: Connection, research_id: int, query: str) -> ResponseModel[ExperimentQueryResponse]:
        """
        Run queries on all result_data in given project. 

        Args:
            db (Connection): The database connection object.
            query (str): SQL query        
        """    