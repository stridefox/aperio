"""
/features/audit/schema/response.py

Implements the response models for the audit feature
"""

import json
from datetime import datetime
from pydantic import BaseModel, field_validator
from typing import Generic, List, Optional, TypeVar

from features.audit.schema.input import QueryType

T = TypeVar("T")

class Page(BaseModel, Generic[T]):
    total: int
    limit: int
    offset: int
    items: List[T]

class PIIPolicyRef(BaseModel):
    policy_id: int
    policy_title: Optional[str] = None

# pymysql returns a JSON column as a string; JSON_ARRAYAGG has no ORDER BY, so sort here
def _parse_pii_policies(value):
    if isinstance(value, (str, bytes)):
        value = json.loads(value)
    return sorted(value or [], key = lambda policy: policy["policy_id"])

class QueryLogEntry(BaseModel):
    query_id: int
    query_text: Optional[str] = None
    query_type: Optional[QueryType] = None
    created_at: Optional[datetime] = None
    created_by: int
    created_by_username: Optional[str] = None
    pii_policies: List[PIIPolicyRef] = []

    @field_validator("pii_policies", mode = "before")
    @classmethod
    def parse_pii_policies(cls, value):
        return _parse_pii_policies(value)

class DataChangeEntry(BaseModel):
    query_id: int
    result_id: int
    experiment_id: int
    research_id: int
    old_data: Optional[str] = None
    updated_data: Optional[str] = None
    query_type: Optional[QueryType] = None
    created_at: Optional[datetime] = None
    created_by: int
    created_by_username: Optional[str] = None
    pii_policies: List[PIIPolicyRef] = []

    @field_validator("pii_policies", mode = "before")
    @classmethod
    def parse_pii_policies(cls, value):
        return _parse_pii_policies(value)

class QueryLogDetail(QueryLogEntry):
    data_changes: List[DataChangeEntry] = []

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
