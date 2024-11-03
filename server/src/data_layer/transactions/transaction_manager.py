"""This file defines our TransactionManager for managing transactions."""
from data_layer.transactions.operations import ComponentPostOperations, SetOperation, ListInsertOperation, \
    ListRemoveOperation, CreateOperation, DeleteRecursiveOperation, UndeleteRecursiveOperation
from data_layer.record_map.record_map import RecordMap
from typing import Any, Union, Dict, List, Tuple
from data_layer.transactions.transactions import *
from sqlalchemy.orm import Session
from data_layer.database import dal


class TransactionManager:
    """
    This file manages transactions. It takes in a list of POST operations, loops through them, shares the session
    between them and executes each one.
    """

    def __init__(self, operations: [ComponentPostOperations]):
        """
        Constructor for the class.
        """
        self.operations = operations
        self.session = dal.session()

    @staticmethod
    def apply_operation(operation: ComponentPostOperations, session: Session) -> Union[RecordMap, Dict, bool]:
        """
        Applies the operation.
        """
        if isinstance(operation, SetOperation):
            transaction = SetTransaction(operation=operation, session=session)
            return transaction.apply_set_operation()
        elif isinstance(operation, ListInsertOperation):
            transaction = ListInsertTransaction(operation=operation, session=session)
            return transaction.apply_list_insert_operation()
        elif isinstance(operation, ListRemoveOperation):
            transaction = ListRemoveTransaction(operation=operation, session=session)
            return transaction.apply_list_remove_operation()
        elif isinstance(operation, CreateOperation):
            transaction = CreateTransaction(operation=operation, session=session)
            return transaction.apply_create_operation()
        elif isinstance(operation, UndeleteRecursiveOperation):
            transaction = UndeleteRecursiveTransaction(operation=operation, session=session)
            return transaction.apply_undelete_recursive_operation()
        elif isinstance(operation, DeleteRecursiveOperation):
            transaction = DeleteRecursiveTransaction(operation=operation, session=session)
            return transaction.apply_delete_recursive_operation()
        else:
            raise ValueError(f"Unknown operation: {operation}")

    def execute(self) -> List[Tuple[str, Union[RecordMap, Dict]]]:
        """
        Loops through the operation list and applies each operation.
        """
        try:
            return_list = []
            for operation in self.operations:
                operation_result = self.apply_operation(operation=operation, session=self.session)
                return_list.append((operation.operation_id, operation_result))
            self.session.commit()
        except Exception as e:
            self.session.rollback()
            raise e

        return return_list
