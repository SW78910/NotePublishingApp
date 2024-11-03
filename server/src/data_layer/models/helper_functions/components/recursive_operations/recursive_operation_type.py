"""This file defines different types of recursive operations."""
from enum import Enum


class RecursiveOperationType(Enum):
    """
    This enum denotes the types of recursive operations that one can make.
    """
    GetRecursive = "get_recursive"
    UndeleteRecursive = "undelete_recursive"
    DeleteRecursive = "delete_recursive"
    HardDelete = "hard_delete"

    @classmethod
    def instantiate_enum(cls, operation_type: str) -> 'RecursiveOperationType':
        """
        Instantiates the enum.
        """
        if operation_type.upper() == "GET_RECURSIVE":
            return cls.GetRecursive
        elif operation_type.upper() == "UNDELETE_RECURSIVE":
            return cls.UndeleteRecursive
        elif operation_type.upper() == "DELETE_RECURSIVE":
            return cls.DeleteRecursive
        elif operation_type.upper() == "HARD_DELETE":
            return cls.HardDelete
        else:
            raise ValueError(f"'{operation_type}' is not a valid operation type.")

