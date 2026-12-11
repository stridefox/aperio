# features/research/literatures/schema/response.py
# Response schemas / Pydantic models for the 'research/literatures' feature.


import json

from pydantic import BaseModel, Field, PositiveInt, field_validator
from typing import Annotated, List, Optional

class LiteratureResponse(BaseModel):
    """
   Respond with literature + attribution info
    
    Args:
        doi: (str): serving as pkey
        title (str): title 
        source (str): source
        deliverable_id (int): most recent relevant deliverable
    """
    doi: Annotated[str, Field(min_length=1,max_length=255)]
    title: Annotated[str, Field(min_length=1,max_length=64)] 
    source: Optional[str] = None
    deliverable_id: PositiveInt
  
class AuthorResponse(BaseModel):
    """
    Return an author's info.

    Args:
    author_id (int): unique id number
    first_name (str): author first name (middle initals, suffixes, or middle names go here too)
    last_name (str): author last name
    profession (str): author profession
    active_since (int): optional: years author has been active
    reference (str): link or otherwise proof that the author exists

    """
    author_id: PositiveInt
    first_name: Optional[Annotated[str, Field(min_length=1,max_length=64)]] = None
    last_name: Optional[Annotated[str, Field(min_length=1,max_length=64)]] = None
    profession: Optional[Annotated[str, Field(min_length=1,max_length=64)]] = None
    active_since: Optional[int] = None
    reference: Optional[str] = None

class WorkResponse(BaseModel):
    """
   Respond with literature + attribution info
    
    Args:
        doi: (str): serving as pkey
        title (str): title 
        source (str): source
        deliverable_id (int): most recent relevant deliverable
        deliverable_title (str): that deliverable's title
        authors (list[AuthorResponse]): pulled via joins to attribution to authors
   
    """
    doi: Annotated[str, Field(min_length=1,max_length=255)]
    title: Annotated[str, Field(min_length=1,max_length=64)] 
    source: Optional[str] = None
    deliverable_id: PositiveInt
    deliverable_title: Optional[str] = None
    authors: List[AuthorResponse] = []

    @field_validator("authors", mode = "before")
    @classmethod
    def parse_authors(cls, value):
        return json.loads(value) if isinstance(value, (str, bytes)) else value
