"""
/features/audit/schema/response.py

Implements the response models for the audit feature
"""

from datetime import datetime
from pydantic import BaseModel
from typing import Generic, Optional, TypeVar

from features.audit.schema.input import QueryType

T = TypeVar("T")

class Page(BaseModel, Generic[T]):
    total: int
    limit: int
    offset: int
    items: list[T]

class QueryLogEntry(BaseModel):
    query_id: int
    query_text: Optional[str] = None
    query_type: Optional[QueryType] = None
    created_at: Optional[datetime] = None
    created_by: int
    created_by_username: Optional[str] = None

class DataChangeEntry(BaseModel):
    query_id: int
    result_id: int
    experiment_id: int
    research_id: int
    old_data: Optional[str] = None
    updated_data: Optional[str] = None
    relevant_pii: Optional[int] = None
    relevant_pii_title: Optional[str] = None
    query_type: Optional[QueryType] = None
    created_at: Optional[datetime] = None
    created_by: int
    created_by_username: Optional[str] = None

class QueryLogDetail(QueryLogEntry):
    data_changes: list[DataChangeEntry] = []

class PIIPolicyResponse(BaseModel):
    policy_id: int
    policy_title: Optional[str] = None
    policy_description: Optional[str] = None
    function_name: Optional[str] = None
    match_pattern: Optional[str] = None
    created_by: int
    created_at: Optional[datetime] = None
    updated_by: Optional[int] = None
    updated_at: Optional[datetime] = None
