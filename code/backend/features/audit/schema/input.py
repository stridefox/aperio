"""
/features/audit/schema/input.py

Provides the input models needed for the audit feature
"""

from datetime import datetime
from pydantic import BaseModel, Field
from typing import Literal, Optional

QueryType = Literal["CREATE", "UPDATE", "DELETE", "SELECT", "ROLLBACK", "INSERT"]

class Pagination(BaseModel):
    limit: int = Field(default = 50, ge = 1, le = 500)
    offset: int = Field(default = 0, ge = 0)

class QueryLogFilters(Pagination):
    created_by: Optional[int] = None
    query_type: Optional[QueryType] = None
    start_date: Optional[datetime] = None
    end_date: Optional[datetime] = None
    pii_policy_id: Optional[int] = None

class DataChangeLogFilters(Pagination):
    query_id: Optional[int] = None
    research_id: Optional[int] = None
    experiment_id: Optional[int] = None
    result_id: Optional[int] = None
    pii_policy_id: Optional[int] = None

class PIIPolicyInput(BaseModel):
    policy_title: str = Field(min_length = 1, max_length = 64)
    policy_description: str = Field(min_length = 1)
    function_name: str = Field(pattern = r"^pii_\w+$", max_length = 64)
    match_pattern: str = Field(min_length = 1, max_length = 1024)
