"""
/database/query_executor.py

Implements the mechanism for executing SQL queries against the database.
"""

# Importing the necessary modules 
from pymysql import Connection, Error
from pymysql.cursors import DictCursor

# Importing from local modules 
from core.exceptions import APIException


class QueryExecutor: 
    def execute_query(self, db_connection: Connection, query: str, return_single: bool = True):
        """
        Executes a SQL query against the database.

        Args: 
            db_connection (Connection): The database connection object.
            query (str): The SQL query to be executed.
            return_single (bool): If True, returns a single record; if False, returns multiple records.
        """
        if return_single:
            return self._retrieve_one_record(db_connection, query)
        else:
            return self._retrieve_multiple_records(db_connection, query)

    def _retrieve_one_record(self, db_connection: Connection, query: str):
        """
        Helper method to retrieve a single record from the database.

        Args: 
            db_connection (Connection): The database connection object.
            query (str): The SQL query to be executed.
        """
        with db_connection.cursor(DictCursor) as cursor:
            try:
                cursor.execute(query)
                result = cursor.fetchone()
                return result
            except Error as e:
                raise APIException(
                    api_status_code = int(e.args[0]),  
                    api_status_message = e.args[1]
                )

    def _retrieve_multiple_records(self, db_connection: Connection, query: str):
        """
        Helper method to retrieve multiple records from the database.

        Args: 
            db_connection (Connection): The database connection object.
            query (str): The SQL query to be executed.
        """
        with db_connection.cursor(DictCursor) as cursor:
            try:
                cursor.execute(query)
                result = cursor.fetchall()
            except Error as e:
                raise APIException(
                    api_status_code = int(e.args[0]), 
                    api_status_message = e.args[1]
                )

            return result

    def execute_procedure(self, db_connection: Connection, procedure_query: str):
        """
        Executes a stored procedure in the database.

        Args:
            db_connection (Connection): The database connection object.
            procedure_query (str): The SQL query to execute the procedure.
        """
        with db_connection.cursor(DictCursor) as cursor:
            try:
                cursor.callproc(procedure_query)

            except Error as e:
                raise APIException(
                    api_status_code = int(e.args[0]), 
                    api_status_message = e.args[1]
                )

    def execute_function(self, db_connection: Connection, function_query: str):
        """
        Executes a function in the database.

        Args:
            db_connection (Connection): The database connection object.
            function_query (str): The SQL query to execute the function.
        """
        with db_connection.cursor(DictCursor) as cursor:
            try:
                cursor.execute(function_query)
                result = cursor.fetchone()
                return result
            except Error as e:
                raise APIException(
                    api_status_code = int(e.args[0]),
                    api_status_message = e.args[1]
                )