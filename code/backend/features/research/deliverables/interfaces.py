# features/research/deliverables/interfaces.py
# Interfaces / abstract base classes for the 'deliverables' sub-feature.
# Status: placeholder - not implemented yet.

from pymysql.connections import Connection
from typing import Protocol, runtime_checkable

from core.response_model import ResponseModel
from features.research.deliverables.schema.response import DeliverableResponse


@runtime_checkable
class DeliverableInterface(Protocol):

    @property
    def purpose(self) -> str:
        """
        Identifies the purpose of the service implementing this interface.
        """
        ...

    def create_deliverable(self, db: Connection, research_id: int, research_data: dict) -> ResponseModel[DeliverableResponse]:
        """Validates input and creates a new deliverable entry in the database."""

    def update_deliverable(self, db: Connection, deliverable_id: int, research_data: dict) -> ResponseModel[DeliverableResponse]:
        """Validates input and updates a new deliverable entry in the database."""

    def delete_deliverable(self, db: Connection, deliverable_id: int) -> ResponseModel[DeliverableResponse]:
        """
        Identifies the purpose of the service implementing this interface.
        """

    def get_deliverable(self, db: Connection, deliverable_id: int) -> ResponseModel[DeliverableResponse]:
        """
        Return deliverable details.
        """


    def assign_task(self, db: Connection, deliverable_id: int, user_id: int) -> ResponseModel[DeliverableResponse]:
        """
        Assign a deliverable to a user.
        """

    def deassign_task(self, db: Connection, deliverable_id: int, user_id: int) -> ResponseModel[DeliverableResponse]:
        """
        Remove the assignment of a deliverable from a user.
        """
   
   