"""This file contains the class representing the set transaction."""
from data_layer.transactions.operations import HardDeleteOperation
from data_layer.record_map.record_map import RecordMap
from data_layer.models.helper_functions.components.core_models.base_dal import BaseComponentsDAL
from sqlalchemy.orm import Session
from typing import Any, Union


class HardDeleteTransaction:
    """
    This class represents the hard delete transaction.
    """
    def __init__(self, operation: HardDeleteOperation, session: Session):
        """
        The constructor for the class.
        """
        self.operation: HardDeleteOperation = operation
        self.session: Session = session

    def apply_hard_delete_operation(self) -> bool:
        """
        Here we hard delete the component. We rely on the cascade at the db level to do this.
        """
        db = BaseComponentsDAL(model=self.operation.table, session=self.session)
        return db.hard_delete(user_id=self.operation.user_id, uuid=self.operation.uuid)
