# features/research/literatures/schema/response.py
# Response schemas / Pydantic models for the 'research/literatures' feature.


from pydantic import BaseModel, Field, PositiveInt
from typing import Annotated

class LiteratureResponse(BaseModel):
    """
   Respond with literature + attribution info
    
    Args:
        doi: (str): serving as pkey
        title (str): title 
        source (str): source
        deliverable_id (int): most recent relevant deliverable
        authors (list[str]): pulled via joins to attribution to authors, last_name attribute
   
    """
    doi: Annotated[str, Field(min_length=1,max_length=255)]
    title: Annotated[str, Field(max_length=64)] 
    source: str | None
    authors: list[str]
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
    first_name: str | None
    last_name: str | None
    profession: str | None
    active_since: int | None
    reference: str | None

class AuthorResponseList(BaseModel):
    """
        Respond with a list of AuthorResponses.
    
        Args:
            output (list[AuthorResponses])
    """
    output: list[AuthorResponse]
    
class LiteratureResponseList(BaseModel):
    """
    Respond with a list of LiteratureResponses.

    Args:
        output (list[LiteratureResponse])
    """
    output: list[LiteratureResponse]