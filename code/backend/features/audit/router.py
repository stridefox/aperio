"""
/features/audit/router.py

Router that implements the audit log and PII policy endpoints.
"""

from fastapi import APIRouter, Depends, Query, status
from typing import Annotated

from core.logging import Logger
from core.requesthelper import RequestIDGenerator
from core.response_model import ResponseModel
from core.security import JWTManager
from database.researchinfo.connection import RelationalDatabaseConnection
from features.audit.interfaces import AuditInterface
from features.audit.services import AuditService
from features.audit.schema.input import DataChangeLogFilters, PIIPolicyInput, QueryLogFilters
from features.audit.schema.response import (
    DataChangeEntry, Page, PIIPolicyResponse, QueryLogDetail, QueryLogEntry
)
from features.auth.schema.input import UserInformation

audit_router = APIRouter(prefix = "/audit", tags = ["Audit"])

audit_logger = Logger("audit_logger").initialize_logger()

jwt_manager = JWTManager()

audit_service: AuditInterface = AuditService()
assert isinstance(audit_service, AuditInterface)

db_conn = RelationalDatabaseConnection().db_connection
req_id = RequestIDGenerator().request_id

Limit = Annotated[int, Query(ge = 1, le = 500)]
Offset = Annotated[int, Query(ge = 0)]

@audit_router.get(
    path = "/query-logs",
    status_code = status.HTTP_200_OK,
    response_model = ResponseModel[Page[QueryLogEntry]]
)
def list_query_logs(
    filters: Annotated[QueryLogFilters, Query()],
    db: db_conn,
    request_id: req_id,
    limit: Limit = 50,
    offset: Offset = 0,
):
    audit_logger.info("GET /audit/query-logs [{}] - Query log list requested".format(request_id))
    return audit_service.list_query_logs(filters, limit, offset, db, request_id)

@audit_router.get(
    path = "/query-logs/{query_id}",
    status_code = status.HTTP_200_OK,
    response_model = ResponseModel[QueryLogDetail]
)
def get_query_log(
    query_id: int,
    db: db_conn,
    request_id: req_id,
):
    audit_logger.info("GET /audit/query-logs/{} [{}] - Query log requested".format(query_id, request_id))
    return audit_service.get_query_log(query_id, db, request_id)

@audit_router.get(
    path = "/data-changes",
    status_code = status.HTTP_200_OK,
    response_model = ResponseModel[Page[DataChangeEntry]]
)
def list_data_changes(
    filters: Annotated[DataChangeLogFilters, Query()],
    db: db_conn,
    request_id: req_id,
    limit: Limit = 50,
    offset: Offset = 0,
):
    audit_logger.info("GET /audit/data-changes [{}] - Data change list requested".format(request_id))
    return audit_service.list_data_changes(filters, limit, offset, db, request_id)

@audit_router.get(
    path = "/pii-policies",
    status_code = status.HTTP_200_OK,
    response_model = ResponseModel[Page[PIIPolicyResponse]]
)
def list_pii_policies(
    db: db_conn,
    request_id: req_id,
    limit: Limit = 50,
    offset: Offset = 0,
):
    audit_logger.info("GET /audit/pii-policies [{}] - PII policy list requested".format(request_id))
    return audit_service.list_pii_policies(limit, offset, db, request_id)

@audit_router.get(
    path = "/pii-policies/{policy_id}",
    status_code = status.HTTP_200_OK,
    response_model = ResponseModel[PIIPolicyResponse]
)
def get_pii_policy(
    policy_id: int,
    db: db_conn,
    request_id: req_id,
):
    audit_logger.info("GET /audit/pii-policies/{} [{}] - PII policy requested".format(policy_id, request_id))
    return audit_service.get_pii_policy(policy_id, db, request_id)

@audit_router.post(
    path = "/pii-policies",
    status_code = status.HTTP_201_CREATED,
    response_model = ResponseModel[PIIPolicyResponse]
)
def create_pii_policy(
    policy: PIIPolicyInput,
    user: Annotated[UserInformation, Depends(jwt_manager.decode_jwt_token)],
    db: db_conn,
    request_id: req_id,
):
    audit_logger.info("POST /audit/pii-policies [{}] - PII policy creation requested by {}".format(request_id, user.username))
    return audit_service.create_pii_policy(policy, user.username, db, request_id)

@audit_router.put(
    path = "/pii-policies/{policy_id}",
    status_code = status.HTTP_200_OK,
    response_model = ResponseModel[PIIPolicyResponse]
)
def update_pii_policy(
    policy_id: int,
    policy: PIIPolicyInput,
    user: Annotated[UserInformation, Depends(jwt_manager.decode_jwt_token)],
    db: db_conn,
    request_id: req_id,
):
    audit_logger.info("PUT /audit/pii-policies/{} [{}] - PII policy update requested by {}".format(policy_id, request_id, user.username))
    return audit_service.update_pii_policy(policy_id, policy, user.username, db, request_id)

@audit_router.delete(
    path = "/pii-policies/{policy_id}",
    status_code = status.HTTP_200_OK,
    response_model = ResponseModel
)
def delete_pii_policy(
    policy_id: int,
    db: db_conn,
    request_id: req_id,
):
    audit_logger.info("DELETE /audit/pii-policies/{} [{}] - PII policy deletion requested".format(policy_id, request_id))
    return audit_service.delete_pii_policy(policy_id, db, request_id)
