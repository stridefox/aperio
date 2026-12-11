"""
/features/audit/interfaces.py

Implements the interface with required functionality for the feature.
"""

from pymysql.connections import Connection
from typing import Protocol, runtime_checkable

from core.response_model import ResponseModel
from features.audit.schema.input import DataChangeLogFilters, PIIPolicyInput, QueryLogFilters
from features.audit.schema.response import (
    DataChangeEntry, Page, PIIPolicyResponse, QueryLogDetail, QueryLogEntry
)

@runtime_checkable
class AuditInterface(Protocol):

    @property
    def purpose(self) -> str:
        ...

    def list_query_logs(self, filters: QueryLogFilters, limit: int, offset: int, db: Connection, request_id: str) -> ResponseModel[Page[QueryLogEntry]]:
        ...

    def get_query_log(self, query_id: int, db: Connection, request_id: str) -> ResponseModel[QueryLogDetail]:
        ...

    def list_data_changes(self, filters: DataChangeLogFilters, limit: int, offset: int, db: Connection, request_id: str) -> ResponseModel[Page[DataChangeEntry]]:
        ...

    def list_pii_policies(self, limit: int, offset: int, db: Connection, request_id: str) -> ResponseModel[Page[PIIPolicyResponse]]:
        ...

    def get_pii_policy(self, policy_id: int, db: Connection, request_id: str) -> ResponseModel[PIIPolicyResponse]:
        ...

    def create_pii_policy(self, policy: PIIPolicyInput, username: str, db: Connection, request_id: str) -> ResponseModel[PIIPolicyResponse]:
        ...

    def update_pii_policy(self, policy_id: int, policy: PIIPolicyInput, username: str, db: Connection, request_id: str) -> ResponseModel[PIIPolicyResponse]:
        ...

    def delete_pii_policy(self, policy_id: int, db: Connection, request_id: str) -> ResponseModel:
        ...
