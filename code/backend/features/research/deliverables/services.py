# features/research/deliverables/services.py
# Business logic for research deliverables and task assignments. Called by the router.
from fastapi import status
from pymysql.connections import Connection
from features.research.deliverables.interfaces import DeliverableInterface
from core.exceptions import APIException
from core.response_model import ResponseModel, APIResponse
from core.logging import Logger
from database.query_executor import QueryExecutor
from features.research.deliverables.query import DeliverableQuery
from features.research.exceptions import NotFound, InvalidInput
from features.research.deliverables.schema.input import DELIVERABLEDETAILS_COLTYPES
from features.research.deliverables.schema.response import DeliverableResponseList, DUserList, DeliverableResponse
from typing import Any
from datetime import datetime

class DeliverableService(DeliverableInterface):
    queryagent = QueryExecutor()
    res_query = DeliverableQuery()
    res_service_logger = Logger("res_service_logger").initialize_logger()


    @property
    def purpose(self) -> str:
        return "Managing the deliverables associated with research projects."
        ...

    def create_deliverable(self, db: Connection, research_id: int, request_id: str, deliverable_data: dict) -> ResponseModel[DeliverableResponse]:
        """
        Validates input and creates a new deliverable entry in the database.

        Args:
            db (Connection): The database connection object.
            deliverable_data(dict): cols to values
        """
        self.res_service_logger.info("Calling for creation of deliverable")
        
        if not (deliverable_data.keys() <= DELIVERABLEDETAILS_COLTYPES):
            raise InvalidInput("Column of that name not found")
        original_due = deliverable_data.get('original_due')
        if original_due is None:
             raise APIException
        started_on = deliverable_data.get('started_on')
        completion_date = deliverable_data.get('completion_date')
        title = deliverable_data.get('title')
        if original_due is None:
             raise APIException
        deliverable_desc = deliverable_data.get('deliverable_desc')
        completion_status = deliverable_data.get('completion_status')
        if completion_status is None:
             raise APIException
        notes = deliverable_data.get('notes')
        if notes is None:
            notes = ""
        research_id = deliverable_data.get('research_id')
        if completion_status is None:
                     raise APIException    
        query = self.queryagent.execute_query(
            db_connection  = db,
            query = self.res_query.CREATEDELIVERABLE,
            params = (research_id,
            original_due,
            research_id,
            started_on,
            completion_date,
            title,
            deliverable_desc,
            completion_status,
            notes)
            )

        # Get new version
        query = self.queryagent.execute_query(
            db_connection = db,
            query = self.res_query.GETLATEST
            )
        if query:
            self.res_service_logger.info("Create /research/add [{}] - Deliverable created successfully for Project: {}".format(request_id, research_id))
            return ResponseModel(
                        server_status_code = status.HTTP_200_OK,
                        request_id = request_id,
                        api_data = APIResponse(
                            api_status_code = 20000,
                            api_status_message = "Deliverable created successfully", 
                            data = DeliverableResponse(**query)
                        )
                    ).to_json_response()
        else:
            raise APIException

    def update_deliverable(self, db: Connection, deliverable_id: int, request_id: str, column_name: str, new_value: Any) -> ResponseModel:
        """
        Validates input and updates a deliverable entry in the database.

        Args:
            db (Connection): The database connection object.
            deliverable_id (int): deliverable id  
            column_name (str): Column to change
            new_value (Any): New value   
        """
        self.res_service_logger.info("Calling for update of Deliverable [{}]".format(deliverable_id))

        if column_name not in DELIVERABLEDETAILS_COLTYPES:
            raise InvalidInput("Column of that name not found")
    
        interim_query = self.res_query.UPDATEDELIVERABLE.format(column_name = column_name)
        query = self.queryagent.execute_query(
            db_connection  = db,
            query = interim_query,
            params = (new_value, deliverable_id,)
            )

        # Get new version
        query = self.queryagent.execute_query(
            db_connection  = db,
            query = self.res_query.GETLATEST
            )
        if query:
            self.res_service_logger.info("PUT /research/update [{}] - Deliverable updated successfully for Deliverable: {}".format(request_id, deliverable_id))
            return ResponseModel(
                        server_status_code = status.HTTP_200_OK,
                        request_id = request_id,
                        api_data = APIResponse(
                            api_status_code = 20000,
                            api_status_message = "Deliverable updated successfully", 
                            data = DeliverableResponse(**query)
                        )
                    ).to_json_response()
        else:
            raise APIException        

    def delete_deliverable(self, db: Connection, deliverable_id: int, request_id: str) -> ResponseModel:
        """
        Deletes deliverable by id.
    
        Args:
            db (Connection): The database connection object.
            deliverable_id (int): deliverable id    
        """
        self.res_service_logger.info("Calling for delete of deliverable [{}]".format(deliverable_id))
        
        try:
            self.queryagent.execute_query(
                db_connection =db,
                query = self.res_query.DELETEDELIVERABLE,
                params = (deliverable_id,)
            )

            self.res_service_logger.info("DELETE /research/remove [{}] - Deliverable removed successfully for Deliverable: {}".format(request_id, deliverable_id))
            return ResponseModel(
                            server_status_code = status.HTTP_200_OK,
                            request_id = request_id,
                            api_data = APIResponse(
                                api_status_code = 20000,
                                api_status_message = "Deliverable removed successfully", 
                            )
                        ).to_json_response()
        except Exception as e:
            raise APIException
    


  
    def get_deliverable(self, db: Connection, deliverable_id: int, request_id: str) -> ResponseModel[DeliverableResponse]:
        """
        Return deliverable details.

        Args:
            db (Connection): The database connection object.
            deliverable_id (int): deliverable id
        """
        self.res_service_logger.info("Calling for read of deliverable [{}]".format(deliverable_id))
                
        interim_query = self.res_query.READDELIVERABLEBYID.format(column_name = 'deliverable_id')
        query = self.queryagent.execute_query(
                    db_connection  = db,
                    query = self.res_query.interim_query,
                    params = (deliverable_id,)
                    )
    
        if query:
            self.res_service_logger.info("GET /research/retrieve [{}] - Deliverable retrieved successfully for Deliverable: {}".format(request_id, deliverable_id))
            return ResponseModel(
                        server_status_code = status.HTTP_200_OK,
                        request_id = request_id,
                        api_data = APIResponse(
                            api_status_code = 20000,
                            api_status_message = "Deliverable read successfully", 
                            data = DeliverableResponse(**query)
                        )
                    ).to_json_response()
        else:
             raise NotFound        

    def _user_assigned (self, db: Connection, deliverable_id: int, user_id: int, request_id: str):
        query = self.queryagent.execute_query(
                        db_connection = db,
                        query = self.res_query.SHOWASSIGNEDUSERS,
                        params=(deliverable_id,)
                        )
        
        if user_id in query:
            return query
        else:
            raise NotFound
    
    def assign_task(self, db: Connection, deliverable_id: int, user_id: int, request_id: str) -> ResponseModel:
        """
        Assign a deliverable to a user.

        Args:
            db (Connection): The database connection object.
            deliverable_id (int): deliverable id
            user_id (int): user id
        """
        self.res_service_logger.info("Calling for assignment of User [{}] to Deliverable [{}]".format(user_id, deliverable_id))
        # conf. proj. exists
        self._confirm_existence_and_retrieve(self, deliverable_id=deliverable_id,request_id=request_id, db=db)
        #conf. user exists
        query = self.queryagent.execute_query(
                        db_connection = db,
                        query = self.res_query.USEREXIST,
                        params=(user_id,)
                        )
        if not query:
            raise NotFound
        # conf. assignment not alr. made    
        query = self.queryagent.execute_query(
                        db_connection = db,
                        query = self.res_query.USEREXIST,
                        params=(user_id,)
                        ) 
        if query:
            raise APIException("Assignment already exists.")
        else:    
            query = self.queryagent.execute_query(
                        db_connection = db,
                        query = self.res_query.CREATEUSERASSIGNMENT,
                        params=(deliverable_id, user_id,)
                        ) 
            self.res_service_logger.info("ASSIGN /research [{}] - Deliverable assigned successfully for Deliverable: {}, User: {}".format(request_id, deliverable_id, user_id))
            return ResponseModel(
                        server_status_code = status.HTTP_200_OK,
                        request_id = request_id,
                        api_data = APIResponse(
                            api_status_code = 20000,
                            api_status_message = "Deliverable assigned successfully", 
                        )
                    ).to_json_response()        

    def deassign_task(self, db: Connection, deliverable_id: int, user_id: int, request_id: str) -> ResponseModel:
        """
        Remove the assignment of a deliverable from a user.
        
        Args:
            db (Connection): The database connection object.
            deliverable_id (int): deliverable id
        """
        self.res_service_logger.info("Calling for removal of User [{}] to Deliverable [{}]".format(user_id, deliverable_id))
        # conf. proj. exists
        self._confirm_existence_and_retrieve(self, deliverable_id=deliverable_id,request_id=request_id, db=db)
        #conf. user exists in TaskAssignment 
        query = self.queryagent.execute_query(
            db_connection = db,
            query = self.res_query.USEREXIST,
            params=(user_id,)
            ) 
        if query:
            query = self.queryagent.execute_query(
                db_connection = db,
                query = self.res_query.DELETETASKASSIGNMENT,
                params=(deliverable_id, user_id,)
                ) 
            self.res_service_logger.info("DEASSIGN /research [{}] - Deliverable de-assigned successfully for Deliverable: {}, User: {}".format(request_id, deliverable_id, user_id))
            return ResponseModel(
                server_status_code = status.HTTP_200_OK,
                request_id = request_id,
                api_data = APIResponse(
                    api_status_code = 20000,
                    api_status_message = "Assignment removed successfully", 
                )
            ).to_json_response()    
        else:      
             raise NotFound("Assignment does not exist") 

    def list_deliverables(self, db: Connection, research_id: int, request_id: str) -> ResponseModel[DeliverableResponseList]:
            """
            List a project's deliverables.
            
            Args:
                db (Connection): The database connection object.
                research_id (int): the project's id
                user_id (int): user id
            """
            self.res_service_logger.info("Calling for read of Users associated with Project [{}]".format(research_id))
            # conf. proj. exists
            query = self.queryagent.execute_query(
                            db_connection = db,
                            query = self.res_query.SHOWMATCHEDDELIVERABLES,
                            params=(research_id, )
                            ) 
            return ResponseModel(
                            server_status_code = status.HTTP_200_OK,
                            request_id = request_id,
                            api_data = APIResponse(
                                api_status_code = 20000,
                                api_status_message = "Assignment removed successfully", 
                                data = DeliverableResponseList(**query)
                            )
            ).to_json_response()

    def list_assignees(self, db: Connection, deliverable_id: int, request_id: str) -> ResponseModel[DUserList]:
            """
            List a deliverable's assignees.

            Args:
                db (Connection): The database connection object.
                deliverable_id (int): deliverable id
            """
            self.res_service_logger.info("Calling for read of Users associated with Project [{}]".format(deliverable_id))
            # conf. proj. exists
            self._confirm_existence_and_retrieve(self, deliverable_id=deliverable_id,request_id=request_id, db=db)
            query = self.queryagent.execute_query(
                            db_connection = db,
                            query = self.res_query.SHOWASSIGNEDUSERS,
                            params=(deliverable_id)
                            )
            
            
            return ResponseModel(
                            server_status_code = status.HTTP_200_OK,
                            request_id = request_id,
                            api_data = APIResponse(
                                api_status_code = 20000,
                                api_status_message = "Assignment removed successfully", 
                                data = DUserList(**query)
                            )
            ).to_json_response()

    def deassign_task(self, db: Connection, deliverable_id: int, user_id: int, request_id: str) -> ResponseModel:
            """
            Remove the assignment of a deliverable from a user.
            
            Args:
                deliverable_id (int): deliverable id
                user_id (int): user id
            """                    
            self.res_service_logger.info("Calling for read of Users associated with Deliverable [{}]".format(deliverable_id))
            # conf. proj. exists
            self._confirm_existence_and_retrieve(self, deliverable_id=deliverable_id,request_id=request_id, db=db)
            query = self.queryagent.execute_query(
                            db_connection = db,
                            query = self.res_query.SHOWASSIGNEDUSERS,
                            params=(deliverable_id, )
                            ) 
            if not (user_id in query):
                 raise InvalidInput
            query = self.queryagent.execute_query(
                            db_connection = db,
                            query = self.res_query.DELETETASKASSIGNMENT,
                            params=(deliverable_id, user_id, )
                            ) 
            return ResponseModel(
                            server_status_code = status.HTTP_200_OK,
                            request_id = request_id,
                            api_data = APIResponse(
                                api_status_code = 20000,
                                api_status_message = "Assignment removed successfully", 
                            )
            ).to_json_response()   
   