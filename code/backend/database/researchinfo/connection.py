"""
/database/connection.py

Provides the connection to the database 
"""

# Importing the necessary modules
from collections.abc import Generator
from fastapi import Depends
from pymysql import connect
from pymysql.connections import Connection
from typing import Annotated

# Importing from local modules 
from core.config import DatabaseConnectionSettings
from core.logging import Logger

# Creating a logger instance for this module
logger = Logger("relational_database_connection").get_logger()

class RelationalDatabaseConnection:
    """
    Provides the connection to the relational database using the settings from
    DatabaseConnectionSettings.
    """
    db_settings = DatabaseConnectionSettings()

    def setup_connection(self):
        """
        Sets up the connection to the database using the settings from
        DatabaseConnectionSettings.
        
        Returns:
            pymysql.connections.Connection: A connection object to the database.
        """
        return connect(
            host=self.db_settings.DB_HOST,
            port=self.db_settings.DB_PORT,
            user=self.db_settings.DB_USER,
            password=self.db_settings.DB_PASSWORD,
            database=self.db_settings.DB_NAME,
            charset='utf8mb4'
        )

    def get_connection(self) -> Generator[Connection, None, None]:
        """
        Retrieves a connection to the database.

        Returns:
            pymysql.connections.Connection: A connection object to the database.
        """
        logger.info("Fetching database connection...")
        connection_info = self.setup_connection()

        try: 
            yield connection_info

        except Exception as e:
            logger.error(f"Error occurred while fetching database connection: {e}")
            raise e

        finally:
            logger.info("Closing database connection...")
            connection_info.close()

    db_connection = Annotated[Connection, Depends(get_connection)]
