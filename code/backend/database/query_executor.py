"""
/database/query_executor.py

Implements the mechanism for executing SQL queries against the database.
"""

# Importing the necessary modules 
from pymysql.connections import Connection

class QueryExecutor: 
    def execute_query(self, db_connection: Connection, query: str):
        pass

    def execute_procedure(self, db_connection: Connection, procedure_name: str):
        pass

    def execute_function(self, db_connection: Connection, function: str):
        pass