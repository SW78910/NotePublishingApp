"""This file defines our TransactionManager for managing transactions."""
from data_layer.transactions.operations import ComponentPostOperations, SetOperation, ListInsertOperation, \
    ListRemoveOperation, CreateOperation, DeleteRecursiveOperation, UndeleteRecursiveOperation, Transaction, \
    HardDeleteOperation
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

    def __init__(self, transaction: Transaction):
        """
        Constructor for the class.
        """
        self.txId: str = transaction.txId
        self.operations: List[ComponentPostOperations] = transaction.operations
        self.session: Session = dal.session()

    @staticmethod
    def apply_operation(operation: ComponentPostOperations, session: Session) -> bool:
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
        elif isinstance(operation, HardDeleteOperation):
            transaction = HardDeleteTransaction(operation=operation, session=session)
            return transaction.apply_hard_delete_operation()
        else:
            raise ValueError(f"Unknown operation: {operation}")

    def execute(self) -> str:
        """
        Loops through the operation list and applies each operation.
        """
        try:
            for operation in self.operations:
                operation_result = self.apply_operation(operation=operation, session=self.session)
                if not operation_result:
                    raise ValueError(f"Unknown silent error raised in operation type {operation.type}.")

            self.session.commit()
        except Exception as e:
            self.session.rollback()
            raise e

        return self.txId
