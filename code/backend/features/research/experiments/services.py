# features/research/experiments/services.py
# Business logic for the 'research/experiments' feature. Called by the router.
from fastapi import status
from pymysql.connections import Connection

# Importing from local modules
from core.response_model import ResponseModel, APIResponse
from core.logging import Logger
from database.query_executor import QueryExecutor
from features.research.deliverables.query import ExperimentQuery
from features.auth.schema.input import UserInformation
from features.research.exceptions import NotFound
from features.research.experiments.schema.input import ExperimentInput, ExperimentResultsInput
from features.research.experiments.schema.response import ExperimentQueryResponse, ExperimentResponse, ExperimentResultsResponse
from features.research.experiments.interfaces import ExperimentInterface
from typing import List
from core.exceptions import APIException

class ExperimentService(ExperimentInterface):
    queryagent = QueryExecutor()
    experiment_query = ExperimentQuery()
    res_service_logger = Logger("res_service_logger").initialize_logger()


    @property
    def purpose(self) -> str:
        return "Managing the experiments and their data."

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
        self.res_service_logger.info("Adding a new experiment entry [{}]".format(request_id))

        self.queryagent.execute_query(
                    db_connection = db,
                    query = self.experiment_query.CREATE_EXP_DETAILS,
                    params = (
                        experiment_info.experiment_id,
                        experiment_info.research_id,
                        experiment_info.deliverable_id,
                        experiment_info.experiment_title,
                        experiment_info.experiment_desc,
                        experiment_info.experiment_method,
                        user_info.created_by
                    ),      
                    ) 
        # verify success
        new_entry = self.queryagent.execute_query(
                    db_connection = db,
                    query = self.experiment_query.GET_NEWEST        
                    ) 
        if not new_entry:
            raise APIException("Did not create entry upon successful command completion.")
        self.res_service_logger.info("Experiment entry added successfully [{}]".format(request_id))
        return ResponseModel(
            server_status_code = status.HTTP_200_OK,
            request_id = request_id,
            api_data = APIResponse(
                api_status_code = 20000,
                api_status_message = "Literature entry updated successfully",
                data = ExperimentResponse(**new_entry)
            )
        ).to_json_response()
        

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
        self.res_service_logger.info("Fetching experiment entry [{}]".format(request_id))
        search = self.queryagent.execute_query(
                    db_connection = db,
                    query = self.experiment_query.GET_EXP_DETAILS,
                    params = (experiment_id)      
                    )
        if not search:
            raise NotFound("ExperimentDetails entry does not exist.") 
        
        self.res_service_logger.info("Experiment entry read successfully [{}]".format(request_id))
        return ResponseModel(
            server_status_code = status.HTTP_200_OK,
            request_id = request_id,
            api_data = APIResponse(
                api_status_code = 20000,
                api_status_message = "Experiment entry read successfully",
                data = ExperimentResponse(**search)
            )
        ).to_json_response()   

    def update_experimentdetails(
            self, 
            db: Connection, 
            experiment_id: int, 
            experiment_info: ExperimentInput) -> ResponseModel:
        """
        Validate input and edit experiment details entry.

        Args:
            db (Connection): The database connection object.
            request_id (int): The ID of the request made. 
            experiment_id (int): The identifier of the relevant experiment.  
            experiment_info (ExperimentInput): New values to be set.
        """
        self.res_service_logger.info("Updating experiment entry [{}]".format(request_id))

        # check experiment exists
        verify = self.queryagent.execute_query(
                    db_connection = db,
                    query = self.experiment_query.GET_EXP_DETAILS,
                    params = (experiment_id),        
                    ) 

        if not verify:
            raise NotFound("ExperimentDetails entry does not exist.")
        
        updated = self.queryagent.execute_query(
                    db_connection = db,
                    query = self.experiment_query.EDIT_EXP_DETAILS,
                    params = (experiment_info.research_id,
                            experiment_info.deliverable_id,
                            experiment_info.experiment_title,
                            experiment_info.experiment_desc,
                            experiment_info.experiment_method,),        
                    ) 

        self.res_service_logger.info("Experiment entry added successfully [{}]".format(request_id))
        return ResponseModel(
            server_status_code = status.HTTP_200_OK,
            request_id = request_id,
            api_data = APIResponse(
                api_status_code = 20000,
                api_status_message = "Experiment entry updated successfully",
                data = ExperimentResponse(**updated)
            )
        ).to_json_response()  
     
    def delete_experimentdetails(
            self, 
            db: Connection, 
            request_id: str,
            experiment_id: int
        ) -> ResponseModel:
        """
        Delete experiment entry.

        Args:
            db (Connection): The database connection object.
            request_id (int): The ID of the request made.
            experiment_id (int): The identifier of the relevant experiment.   
        """
        self.res_service_logger.info("Deleting experiment entry [{}]".format(request_id))

        # check experiment exists
        verify = self.queryagent.execute_query(
                    db_connection = db,
                    query = self.experiment_query.GET_EXP_DETAILS,
                    params = (experiment_id, ),        
                    ) 

        if not verify:
            raise NotFound("ExperimentDetails entry does not exist.")
        
        self.queryagent.execute_query(
                    db_connection = db,
                    query = self.experiment_query.DELETE_EXP_DETAILS,
                    params = (experiment_id, ),        
                    ) 
        self.res_service_logger.info("Experiment entry deleted successfully [{}]".format(request_id))
        return ResponseModel(
            server_status_code = status.HTTP_200_OK,
            request_id = request_id,
            api_data = APIResponse(
                api_status_code = 20000,
                api_status_message = "Experiment entry deleted successfully",
                data = ExperimentResponse(**verify)
            )
        ).to_json_response()   
    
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
        self.res_service_logger.info("Fetching experiment by deliverable [{}]".format(request_id))
        
        # verify deliverable exists
        verify = self.queryagent.execute_query(
                    db_connection = db,
                    query = self.experiment_query.DELIVERABLE_CHECK,
                    params = (deliverable_id),        
                    )
        if not verify:
                    raise NotFound("Deliverable entry does not exist.")  
        
        query = self.queryagent.execute_query(
                    db_connection = db,
                    query = self.experiment_query.DELIVERABLE_EXPERIMENTS,
                    params = (deliverable_id, limit, skip),
                    return_single = False         
                    ) 
        self.res_service_logger.info("Fetch ended successfully [{}]".format(request_id))
        return ResponseModel(
            server_status_code = status.HTTP_200_OK,
            request_id = request_id,
            api_data = APIResponse(
                api_status_code = 20000,
                api_status_message = "ExperimentDetails entries read successfully",
                data = [ExperimentResponse(**q) for q in (query or [])]
            )
        ).to_json_response()   
    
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
        self.res_service_logger.info("Fetching experiment by project [{}]".format(request_id))
        
        # verify project exists
        verify = self.queryagent.execute_query(
                    db_connection = db,
                    query = self.experiment_query.PROJECT_CHECK,
                    params = (project_id,),        
                    ) 
        if not verify:
            raise NotFound("Project entry does not exist.") 
        query = self.queryagent.execute_query(
                    db_connection = db,
                    query = self.experiment_query.PROJECT_EXPERIMENTS,
                    params = (project_id, limit, skip,),
                    return_single = False         
                    ) 
        self.res_service_logger.info("Experiment entry added successfully [{}]".format(request_id))
        return ResponseModel(
            server_status_code = status.HTTP_200_OK,
            request_id = request_id,
            api_data = APIResponse(
                api_status_code = 20000,
                api_status_message = "ExperimentDetails entries read successfully",
                data = [ExperimentResponse(**q) for q in (query or [])]
            )
        ).to_json_response()
    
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
            exp_result_info (ExperimentResultsInput): Entry.
        """
        self.res_service_logger.info("Inserting experiment result [{}]".format(request_id))
                
        
        # check experiment exists
        verify = self.queryagent.execute_query(
                    db_connection = db,
                    query = self.experiment_query.GET_EXP_DETAILS,
                    params = (ExperimentResultsInput.experiment_id),        
                    ) 
    
        if not verify:
            raise NotFound("Relevant ExperimentDetails entry does not exist.")


        self.queryagent.execute_query(
            db_connection = db,
            query = self.experiment_query.ADD_RESULT_ENTRY,
            params = (
                exp_result_info.experiment_id,
                exp_result_info.research_idL,
                exp_result_info.result_value, 
                exp_result_info.metric,
                exp_result_info.result_desc),      
            ) 
        
        # verify success
        new_entry = self.queryagent.execute_query(
                    db_connection = db,
                    query = self.experiment_query.GET_NEWEST_RESULT        
                    ) 
        if not new_entry:
                    raise APIException("Did not create entry upon successful command completion.")
        else:
            self.res_service_logger.info("Experiment result entry added successfully [{}]".format(request_id))
        
        return ResponseModel(
            server_status_code = status.HTTP_200_OK,
            request_id = request_id,
            api_data = APIResponse(
                api_status_code = 20000,
                api_status_message = "Experiment result entry added successfully",
                data = ExperimentResultsResponse(**new_entry)
            )
        ).to_json_response()

        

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
        self.res_service_logger.info("Updating experiment result [{}]".format(request_id))
                
        
        # check experiment exists
        verify = self.queryagent.execute_query(
                    db_connection = db,
                    query = self.experiment_query.GET_EXP_DETAILS,
                    params = (exp_result_info.experiment_id),        
                    ) 
    
        if not verify:
            raise NotFound("Relevant ExperimentDetails entry does not exist.")


        stub=self.experiment_query.EDIT_RESULT_ENTRY.format(query=where)
                       
        self.queryagent.execute_query(
            db_connection = db,
            query = stub,
            params = (
                exp_result_info.experiment_id,
                exp_result_info.research_idL,
                exp_result_info.result_value, 
                exp_result_info.metric,
                exp_result_info.result_desc
            ),      
            ) 
        
       
        self.res_service_logger.info("Experiment result entries updated successfully [{}]".format(request_id))
        
        return ResponseModel(
            server_status_code = status.HTTP_200_OK,
            request_id = request_id,
            api_data = APIResponse(
                api_status_code = 20000,
                api_status_message = "Experiment result entries updated successfully",
                data = None
            )
        ).to_json_response()


    def delete_experiment_result(
            self, 
            db: Connection, 
            request_id: str,  
            experiment_id: int,
            where: str
        ) -> ResponseModel[ExperimentResultsResponse]:
        """
        Deletes entries where where_clause = true.

        Args:
            db (Connection): The database connection object.
            request_id (int): The ID of the request made. 
            experiment_id (int): The ID of the experiment the data is from.
            where (str): the filter query.
        """ 
        self.res_service_logger.info("Updating experiment result [{}]".format(request_id))
          
         # check experiment exists
        verify = self.queryagent.execute_query(
                    db_connection = db,
                    query = self.experiment_query.GET_EXP_DETAILS,
                    params = (experiment_id,),        
                    ) 
    
        if not verify:
            raise NotFound("Relevant ExperimentDetails entry does not exist.")
        stub=self.experiment_query.REMOVE_RESULT_ENTRY.format(query=where)
          
        self.queryagent.execute_query(
            db_connection = db,
            query = stub,
            params = (experiment_id,
            ),      
            ) 
        self.res_service_logger.info("Experiment result entries deleted successfully [{}]".format(request_id))
        
        return ResponseModel(
            server_status_code = status.HTTP_200_OK,
            request_id = request_id,
            api_data = APIResponse(
                api_status_code = 20000,
                api_status_message = "Experiment result entries deleted successfully",
                data = None
            )
        ).to_json_response()

