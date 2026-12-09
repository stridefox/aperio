# features/research/experiments/interfaces.py
# Interfaces / abstract base classes for the 'research/experiments' feature.
# Status: placeholder - not implemented yet.


from pymysql.connections import Connection
from typing import Protocol, runtime_checkable, TextIO

from core.response_model import ResponseModel
from features.research.experiments.schema.response import ExperimentResponse


@runtime_checkable
class ExperimentInterface(Protocol):

    @property
    def purpose(self) -> str:
        """
        Identifies the purpose of the service implementing this interface.
        """
        ...

    def create_experiment(self, db: Connection, experiment_id: int, deliverable_id: int, research_data: dict) -> ResponseModel[ExperimentResponse]:
        """
        Validate input and create experiment entry.

        Args:
            db (Connection): The database connection object.
            experiment_id (int): The identifier of the relevant experiment.
            deliverable_id (int): The unique identifier of the relevant deliverable.
            research_data (dict): A dictionary containing the data. Validation of the data should be performed in this method. 
    
        """

    def get_experiment(self, db: Connection, experiment_id: int, deliverable_id: int) -> ExperimentResponse:
        """
        Return experiment details.

        Args:
            db (Connection): The database connection object.
            experiment_id (int): The identifier of the relevant experiment.
            deliverable_id (int): The unique identifier of the relevant deliverable.
        
        """

    def update_experiment(self, db: Connection, experiment_id: int, research_data: dict) -> ResponseModel[ExperimentResponse]:
        """
        Validate input and edit experiment details entry.

        Args:
            db (Connection): The database connection object.
            experiment_id (int): The identifier of the relevant experiment.
            deliverable_id (int): The unique identifier of the relevant deliverable.
            research_data (dict): A dictionary containing the data. Validation of the data should be performed in this method. 
           
        """

    def delete_experiment(self, db: Connection, experiment_id: int, deliverable_id: int) -> ResponseModel[ExperimentResponse]:
        """
        Delete experiment entry.


        Args:
            db (Connection): The database connection object.
            experiment_id (int): The identifier of the relevant experiment.
            deliverable_id (int): The unique identifier of the relevant deliverable.
        
        """

    def import_experiment_results(self, db: Connection, deliverable_id: int, experiment_id: int, file: TextIO) -> ResponseModel:
        """
        Mass-updates experiment results from a file.

        Args:
            db (Connection): The database connection object.
            experiment_id (int): The identifier of the relevant experiment.
            deliverable_id (int): The unique identifier of the relevant deliverable.
            file (TextIO): file with values.
        
        """

    def create_new_experiment_result(self, db: Connection, experiment_id: int, input_data: dict) -> ResponseModel[ExperimentResponse]:
        """
        Add a new result.

        Args:
            db (Connection): The database connection object.
            experiment_id (int): The identifier of the relevant experiment.
            deliverable_id (int): The unique identifier of the relevant deliverable.
            research_data (dict): A dictionary containing the data. Validation of the data should be performed in this method. 
           
        """

    def edit_experiment_result(self, db: Connection, experiment_id: int, new_data: dict, where: str) -> ResponseModel[ExperimentResponse]:
        """
        Edit experiment-specific results where where_clause = true.

        Args:
            db (Connection): The database connection object.
            experiment_id (int): The identifier of the relevant experiment.
            deliverable_id (int): The unique identifier of the relevant deliverable.
            research_data (dict): A dictionary containing the data. Validation of the data should be performed in this method. 
            where_clause (str):
        """

    def delete_experiment_result(self, db: Connection, where: str) -> ResponseModel:
        """
        Deletes entries where where_clause = true.

        Args:
            db (Connection): The database connection object.
            experiment_id (int): The identifier of the relevant experiment.
            deliverable_id (int): The unique identifier of the relevant deliverable.
            where_clause (str): Predicate.
        """ 

    def query_result_data(self, db: Connection, query: str) -> ResponseModel[ExperimentResponse]:
        """
        Run queries on all result_data. 

        Args:
            db (Connection): The database connection object.
            query (str): SQL query        
        """    
    
    def experiment_results_to_table(self, db: Connection, experiment_id: int) -> ResponseModel[ExperimentResponse]:
        """
        TENTATIVE: format results of single experiment as one table.

        Args:
            db (Connection): The database connection object.
            experiment_id (int): The identifier of the relevant experiment.
            deliverable_id (int): The unique identifier of the relevant deliverable.         
        """                          