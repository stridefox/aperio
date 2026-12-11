"""
/database/connection.py

Provides the connection to the database 
"""

# Importing the necessary modules
from collections.abc import Generator
from dbutils.pooled_db import PooledDB
from fastapi import Depends
import pymysql
from pymysql.connections import Connection
from typing import Annotated
from database.query_executor import QueryExecutor

# Importing from local modules 
from core.config import DatabaseConnectionSettings
from core.logging import Logger

# Creating a logger instance for this module
logger = Logger("relational_database_connection").initialize_logger()

class RelationalDatabaseConnection:
    """
    Provides a pooled connection to the relational database using the settings
    from DatabaseConnectionSettings.
    """
    db_settings = DatabaseConnectionSettings()
    pool = PooledDB(
        creator=pymysql,
        maxconnections=10,
        mincached=0,
        maxcached=5,
        blocking=True,
        host=db_settings.DB_HOST,
        port=db_settings.DB_PORT,
        user=db_settings.DB_USER,
        password=db_settings.DB_PASSWORD,
        database=db_settings.DB_NAME,
        charset='utf8mb4', 
        autocommit=True
    )

    @classmethod
    def setup_connection(cls) -> Connection:
        """
        Borrows a connection from the database connection pool.
        
        Returns:
            pymysql.connections.Connection: A pooled connection object to the database.
        """
        return cls.pool.connection()

    @staticmethod
    def get_connection() -> Generator[Connection, None, None]:
        """
        Retrieves a connection from the database pool and returns it when done.

        Returns:
            pymysql.connections.Connection: A connection object to the database.
        """
        logger.info("Fetching database connection from pool...")
        connection_info = RelationalDatabaseConnection.setup_connection()

        try: 
            yield connection_info

        except Exception as e:
            logger.error(f"Error occurred while fetching database connection: {e}")
            raise e

        finally:
            logger.info("Returning database connection to pool...")
            try:
                QueryExecutor().execute_query(connection_info, "SET @aperio_user_id = %s", (None,))
                connection_info.close()
            except Exception:    
                connection_info.close()

    db_connection = Annotated[Connection, Depends(get_connection)]
