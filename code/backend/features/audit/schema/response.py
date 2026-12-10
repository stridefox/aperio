"""
/features/audit/schema/response.py

Implements the response models for the audit feature
"""

import json
from datetime import datetime
from pydantic import BaseModel, field_validator
from typing import Generic, Optional, TypeVar

from features.audit.schema.input import QueryType

T = TypeVar("T")

class Page(BaseModel, Generic[T]):
    total: int
    limit: int
    offset: int
    items: list[T]

class PIIPolicyRef(BaseModel):
    policy_id: int
    policy_title: Optional[str] = None

class RedactedEntry(BaseModel):
    pii_policies: list[PIIPolicyRef] = []

    # MySQL returns the JSON_ARRAYAGG column as a string, or NULL when no policy applied
    @field_validator("pii_policies", mode = "before")
    @classmethod
    def _parse_pii_policies(cls, value):
        if value is None:
            return []
        if isinstance(value, (str, bytes)):
            value = json.loads(value)
        return sorted(value, key = lambda policy: policy["policy_id"])

class QueryLogEntry(RedactedEntry):
    query_id: int
    query_text: Optional[str] = None
    query_type: Optional[QueryType] = None
    created_at: Optional[datetime] = None
    created_by: int
    created_by_username: Optional[str] = None

class DataChangeEntry(RedactedEntry):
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
