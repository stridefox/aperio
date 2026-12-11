# features/research/dependencies.py
# Database dependency for the research routes: sets @aperio_user_id, which the research
# triggers use to fill created_by/updated_by, and clears it before the pooled connection is reused.
from collections.abc import Generator
from typing import Annotated

from fastapi import Depends, Request
from pymysql.connections import Connection

from database.researchinfo.connection import RelationalDatabaseConnection

db_conn = RelationalDatabaseConnection().db_connection


def acting_db(request: Request, db: db_conn) -> Generator[Connection, None, None]:
    # request.state.user_info is set by validate_user_access, a router-level dependency that runs first
    with db.cursor() as cursor:
        cursor.execute(
            "SET @aperio_user_id = (SELECT user_id FROM Users WHERE username = %s)",
            (request.state.user_info.username,)
        )
    try:
        yield db
    finally:
        with db.cursor() as cursor:
            cursor.execute("SET @aperio_user_id = NULL")


ActingDB = Annotated[Connection, Depends(acting_db)]
