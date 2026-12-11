"""
/features/audit/schema/input.py

Provides the input models needed for the audit feature
"""

from datetime import datetime
from pydantic import BaseModel, Field, model_validator
from typing import Literal, Optional

QueryType = Literal["CREATE", "UPDATE", "DELETE", "SELECT", "ROLLBACK", "INSERT"]

class QueryLogFilters(BaseModel):
    """
    Optional filters for the query log list. Filters left as None are not applied.

    Attributes:
        created_by (Optional[int]): Only queries run by this user.
        query_type (Optional[QueryType]): Only queries of this type.
        start_date (Optional[datetime]): Only queries run at or after this time.
        end_date (Optional[datetime]): Only queries run at or before this time.
        pii_policy_id (Optional[int]): Only queries this PII policy redacted.
    """
    created_by: Optional[int] = None
    query_type: Optional[QueryType] = None
    start_date: Optional[datetime] = None
    end_date: Optional[datetime] = None
    pii_policy_id: Optional[int] = None

    @model_validator(mode = "after")
    def check_date_range(self):
        if self.start_date and self.end_date and self.start_date > self.end_date:
            raise ValueError("start_date must be on or before end_date")
        return self

class DataChangeLogFilters(BaseModel):
    """
    Optional filters for the data change log list. Filters left as None are not applied.

    Attributes:
        query_id (Optional[int]): Only changes made by this logged query.
        research_id (Optional[int]): Only changes to this research project's results.
        experiment_id (Optional[int]): Only changes to this experiment's results.
        result_id (Optional[int]): Only changes to this result.
        pii_policy_id (Optional[int]): Only changes this PII policy redacted.
    """
    query_id: Optional[int] = None
    research_id: Optional[int] = None
    experiment_id: Optional[int] = None
    result_id: Optional[int] = None
    pii_policy_id: Optional[int] = None

class PIIPolicyInput(BaseModel):
    """
    Input for creating or updating a PII policy.

    Attributes:
        policy_title (str): Unique name of the policy.
        policy_description (str): What the policy redacts and why.
        function_name (str): The SQL redaction function to apply, named pii_<something>.
        match_pattern (str): The regular expression the function redacts.
    """
    policy_title: str = Field(min_length = 1, max_length = 64)
    policy_description: str = Field(min_length = 1)
    function_name: str = Field(pattern = r"^pii_\w+$", max_length = 64)
    match_pattern: str = Field(min_length = 1, max_length = 1024)
