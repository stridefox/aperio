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
    @staticmethod
    def _raise_db_exception(e: Error):
        code = int(e.args[0]) if e.args else 50000
        api_status_code = code if 10000 <= code < 60000 else 40000
        api_status_message = e.args[1] if len(e.args) > 1 else str(e)
        raise APIException(
            api_status_code = api_status_code,
            api_status_message = api_status_message
        )

    def execute_query(
        self,
        db_connection: Connection,
        query: str,
        params: tuple | None = None,
        return_single: bool = True
    ):
        """
        Executes a SQL query against the database.

        Args: 
            db_connection (Connection): The database connection object.
            query (str): The SQL query to be executed (using %s placeholders).
            params (tuple | None): The parameter values to bind to the query.
            return_single (bool): If True, returns a single record; if False, returns multiple records.
        """
        if return_single:
            return self._retrieve_one_record(db_connection, query, params)
        else:
            return self._retrieve_multiple_records(db_connection, query, params)

    def _retrieve_one_record(
        self,
        db_connection: Connection,
        query: str,
        params: tuple | None = None
    ):
        """
        Helper method to retrieve a single record from the database.

        Args: 
            db_connection (Connection): The database connection object.
            query (str): The SQL query to be executed.
            params (tuple | None): The parameter values to bind to the query.
        """
        with db_connection.cursor(DictCursor) as cursor:
            try:
                cursor.execute(query, params)
                result = cursor.fetchone()
                return result
            except Error as e:
                self._raise_db_exception(e)

    def _retrieve_multiple_records(
        self,
        db_connection: Connection,
        query: str,
        params: tuple | None = None
    ):
        """
        Helper method to retrieve multiple records from the database.

        Args: 
            db_connection (Connection): The database connection object.
            query (str): The SQL query to be executed.
            params (tuple | None): The parameter values to bind to the query.
        """
        with db_connection.cursor(DictCursor) as cursor:
            try:
                cursor.execute(query, params)
                result = cursor.fetchall()
            except Error as e:
                self._raise_db_exception(e)

            return result

    def execute_multiple_queries(
        self,
        db_connection: Connection,
        queries: list[str],
        params: list[tuple] = []
    ):
        """
        Executes multiple queries in the database.

        Args:
            db_connection (Connection): The database connection object.
            queries (list[str]): The list of SQL queries to be executed.
            params (list[tuple]): The list of parameter values to bind to the queries.
        """
        with db_connection.cursor(DictCursor) as cursor:
            try:
                for query, param in zip(queries, params):
                    cursor.execute(query, param)
            except Error as e:
                self._raise_db_exception(e)

    def execute_procedure(
        self,
        db_connection: Connection,
        procedure_query: str,
        params: tuple = ()
    ):
        """
        Executes a stored procedure in the database.

        Args:
            db_connection (Connection): The database connection object.
            procedure_query (str): The name of the stored procedure to execute.
            params (tuple): The parameter values to pass to the procedure.
        """
        with db_connection.cursor(DictCursor) as cursor:
            try:
                cursor.callproc(procedure_query, params)

            except Error as e:
                self._raise_db_exception(e)

    def execute_function(
        self,
        db_connection: Connection,
        function_query: str,
        params: tuple | None = None
    ):
        """
        Executes a function in the database.

        Args:
            db_connection (Connection): The database connection object.
            function_query (str): The SQL query to execute the function.
            params (tuple | None): The parameter values to bind to the query.
        """
        with db_connection.cursor(DictCursor) as cursor:
            try:
                cursor.execute(function_query, params)
                result = cursor.fetchone()
                return result
            except Error as e:
                self._raise_db_exception(e)