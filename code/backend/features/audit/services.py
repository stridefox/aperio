"""
/features/audit/services.py

Implements the service layer for the audit feature.
"""

from fastapi import status
from pymysql.connections import Connection

from core.logging import Logger
from core.response_model import ResponseModel, APIResponse
from core.exceptions import APIException
from database.query_executor import ROW_REFERENCED, QueryExecutor
from features.audit.exceptions import PIIPolicyNotFound, QueryLogNotFound
from features.audit.interfaces import AuditInterface
from features.audit.query import AuditQuery
from features.audit.schema.input import DataChangeLogFilters, PIIPolicyInput, QueryLogFilters
from features.audit.schema.response import (
    DataChangeEntry, Page, PIIPolicyResponse, QueryLogDetail, QueryLogEntry
)

class AuditService(AuditInterface):
    queryagent = QueryExecutor()
    audit_query = AuditQuery()
    audit_service_logger = Logger("audit_service_logger").initialize_logger()

    @property
    def purpose(self) -> str:
        return "Handles reading the audit logs and managing PII policies."

    def _success_response(self, message: str, request_id: str, data = None, server_status_code: int = status.HTTP_200_OK):
        return ResponseModel(
            server_status_code = server_status_code,
            request_id = request_id,
            api_data = APIResponse(
                api_status_code = server_status_code * 100,
                api_status_message = message,
                data = data
            )
        ).to_json_response()

    def _fetch_pii_policy(self, policy_id: int, db: Connection, request_id: str) -> PIIPolicyResponse:
        policy = self.queryagent.execute_query(db, self.audit_query.GET_PII_POLICY, (policy_id,))

        if not policy:
            self.audit_service_logger.warning("PII policy {} not found [{}]".format(policy_id, request_id))
            raise PIIPolicyNotFound(request_id = request_id, data = {"policy_id": policy_id})

        return PIIPolicyResponse.model_validate(policy)

    def list_query_logs(self, filters: QueryLogFilters, db: Connection, request_id: str):
        self.audit_service_logger.info("Listing query logs [{}]".format(request_id))

        filter_params = (
            filters.created_by, filters.created_by,
            filters.query_type, filters.query_type,
            filters.start_date, filters.start_date,
            filters.end_date, filters.end_date,
            filters.pii_policy_id, filters.pii_policy_id,
        )

        total = self.queryagent.execute_query(db, self.audit_query.COUNT_QUERY_LOGS, filter_params)
        rows = self.queryagent.execute_query(
            db,
            self.audit_query.LIST_QUERY_LOGS,
            filter_params + (filters.limit, filters.offset),
            return_single = False
        )

        page = Page[QueryLogEntry](
            total = total.get("total", 0),
            limit = filters.limit,
            offset = filters.offset,
            items = [QueryLogEntry.model_validate(row) for row in rows]
        )
        return self._success_response("Query logs retrieved", request_id, page)

    def get_query_log(self, query_id: int, db: Connection, request_id: str):
        self.audit_service_logger.info("Getting query log {} [{}]".format(query_id, request_id))

        entry = self.queryagent.execute_query(db, self.audit_query.GET_QUERY_LOG, (query_id,))

        if not entry:
            self.audit_service_logger.warning("Query log {} not found [{}]".format(query_id, request_id))
            raise QueryLogNotFound(request_id = request_id, data = {"query_id": query_id})

        changes = self.queryagent.execute_query(
            db,
            self.audit_query.LIST_DATA_CHANGES_FOR_QUERY,
            (query_id,),
            return_single = False
        )

        detail = QueryLogDetail(
            **entry,
            data_changes = [DataChangeEntry.model_validate(row) for row in changes]
        )
        return self._success_response("Query log retrieved", request_id, detail)

    def list_data_changes(self, filters: DataChangeLogFilters, db: Connection, request_id: str):
        self.audit_service_logger.info("Listing data changes [{}]".format(request_id))

        filter_params = (
            filters.query_id, filters.query_id,
            filters.research_id, filters.research_id,
            filters.experiment_id, filters.experiment_id,
            filters.result_id, filters.result_id,
            filters.pii_policy_id, filters.pii_policy_id,
        )

        total = self.queryagent.execute_query(db, self.audit_query.COUNT_DATA_CHANGES, filter_params)
        rows = self.queryagent.execute_query(
            db,
            self.audit_query.LIST_DATA_CHANGES,
            filter_params + (filters.limit, filters.offset),
            return_single = False
        )

        page = Page[DataChangeEntry](
            total = total.get("total", 0),
            limit = filters.limit,
            offset = filters.offset,
            items = [DataChangeEntry.model_validate(row) for row in rows]
        )
        return self._success_response("Data changes retrieved", request_id, page)

    def list_pii_policies(self, db: Connection, request_id: str):
        self.audit_service_logger.info("Listing PII policies [{}]".format(request_id))

        rows = self.queryagent.execute_query(
            db,
            self.audit_query.LIST_PII_POLICIES,
            return_single = False
        )

        policies = [PIIPolicyResponse.model_validate(row) for row in rows]
        return self._success_response("PII policies retrieved", request_id, policies)

    def get_pii_policy(self, policy_id: int, db: Connection, request_id: str):
        self.audit_service_logger.info("Getting PII policy {} [{}]".format(policy_id, request_id))

        policy = self._fetch_pii_policy(policy_id, db, request_id)
        return self._success_response("PII policy retrieved", request_id, policy)

    def create_pii_policy(self, policy: PIIPolicyInput, username: str, db: Connection, request_id: str):
        self.audit_service_logger.info("Creating PII policy '{}' [{}]".format(policy.policy_title, request_id))

        self.queryagent.execute_query(
            db,
            self.audit_query.CREATE_PII_POLICY,
            (policy.policy_title, policy.policy_description,
             policy.function_name, policy.match_pattern, username)
        )

        created = self.queryagent.execute_query(db, self.audit_query.GET_LAST_INSERTED_PII_POLICY)
        return self._success_response(
            "PII policy created",
            request_id,
            PIIPolicyResponse.model_validate(created),
            server_status_code = status.HTTP_201_CREATED
        )

    def update_pii_policy(self, policy_id: int, policy: PIIPolicyInput, username: str, db: Connection, request_id: str):
        self.audit_service_logger.info("Updating PII policy {} [{}]".format(policy_id, request_id))

        self._fetch_pii_policy(policy_id, db, request_id)

        self.queryagent.execute_query(
            db,
            self.audit_query.UPDATE_PII_POLICY,
            (policy.policy_title, policy.policy_description,
             policy.function_name, policy.match_pattern, username, policy_id)
        )

        updated = self._fetch_pii_policy(policy_id, db, request_id)
        return self._success_response("PII policy updated", request_id, updated)

    def delete_pii_policy(self, policy_id: int, db: Connection, request_id: str):
        self.audit_service_logger.info("Deleting PII policy {} [{}]".format(policy_id, request_id))

        self._fetch_pii_policy(policy_id, db, request_id)
        try:
            self.queryagent.execute_query(db, self.audit_query.DELETE_PII_POLICY, (policy_id,))
        except APIException as error:
            if error.api_status_code == ROW_REFERENCED:
                error.api_status_message = "This policy has redacted logged entries, so it can't be deleted. Edit it instead."
            error.request_id = request_id
            raise

        return self._success_response("PII policy deleted", request_id)
