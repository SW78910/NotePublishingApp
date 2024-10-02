from typing import List, Any, Tuple, Optional
from enum import Enum


class RecursiveOperationType(Enum):
    SetRecursive = "set"
    GetRecursive = "get_recursive"
    SoftDelete = "soft_delete"
    HardDelete = "hard_delete"

    @classmethod
    def instantiate_enum(cls, operation_type: str) -> 'RecursiveOperationType':
        if operation_type.upper() == "SET":
            return cls.SetRecursive
        if operation_type.upper() == "SOFT_DELETE":
            return cls.SoftDelete
        elif operation_type.upper() == "HARD_DELETE":
            return cls.HardDelete
        elif operation_type.upper() == "GET_RECURSIVE":
            return cls.GetRecursive
        else:
            raise ValueError(f"'{operation_type}' is not a valid operation type.")

