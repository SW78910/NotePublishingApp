from typing import List, Any, Tuple, Optional
from enum import Enum


class RecursiveOperationType(Enum):
    GetRecursive = "get_recursive"
    SetDeletedRecursive = "set_deleted_recursive"
    HardDelete = "hard_delete"

    @classmethod
    def instantiate_enum(cls, operation_type: str) -> 'RecursiveOperationType':
        if operation_type.upper() == "SET_DELETED_RECURSIVE":
            return cls.SetDeletedRecursive
        elif operation_type.upper() == "HARD_DELETE":
            return cls.HardDelete
        elif operation_type.upper() == "GET_RECURSIVE":
            return cls.GetRecursive
        else:
            raise ValueError(f"'{operation_type}' is not a valid operation type.")

