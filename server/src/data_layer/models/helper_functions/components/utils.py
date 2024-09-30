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


def set_core_conditions(user_id: int, uuid: str, check_deleted: bool) -> List[Tuple[str, Any]]:
    conditions = []

    if not any(field == "uuid" for field, value in conditions):
        conditions.append(("uuid", uuid))

    if not any(field == "user_id" for field, value in conditions):
        conditions.append(("user_id", user_id))

    if check_deleted is False:
        conditions.append(("deleted", False))

    return conditions
