from typing import Any, List, Union, Literal, Optional, Tuple
from pydantic import BaseModel
from enum import Enum
from data_layer.models.helper_functions.components.model_mapping import ModelType


class OperationVariants(Enum):
    Set = "set"
    List_Insert = "list_insert"
    List_Remove = "list_remove"
    Get_Individual = "get_individual"
    Get_Recursive = "get_recursive"
    Hard_Delete = "hard_delete"

    @classmethod
    def instantiate_enum(cls, operation_type: str) -> 'OperationVariants':
        if operation_type.upper() == "SET":
            return cls.Set
        elif operation_type.upper() == "LIST_INSERT":
            return cls.List_Insert
        elif operation_type.upper() == "LIST_REMOVE":
            return cls.List_Remove
        elif operation_type.upper() == "GET_INDIVIDUAL":
            return cls.Get_Individual
        elif operation_type.upper() == "GET_RECURSIVE":
            return cls.Get_Recursive
        elif operation_type.upper() == "HARD_DELETE":
            return cls.Hard_Delete
        else:
            raise ValueError(f"'{operation_type}' is not a valid operation type.")


class BaseOperation(BaseModel):
    table: str
    uuid: str
    user_id: int
    key: List[str]
    value: Any

    class Config:
        extra = "forbid"


class SetOperation(BaseOperation):
    type: Literal[OperationVariants.Set] = OperationVariants.Set


class ListInsertOperation(BaseOperation):
    where: Union[Literal["prepend", "append"], dict]
    type: Literal[OperationVariants.List_Insert] = OperationVariants.List_Insert


class ListRemoveOperation(BaseOperation):
    type: Literal[OperationVariants.List_Remove] = OperationVariants.List_Remove


UpdateOperations = Union[SetOperation, ListInsertOperation, ListRemoveOperation]


class GetIndividualOperation(BaseModel):
    table: str
    uuid: str
    user_id: int
    type: Literal[OperationVariants.Get_Individual] = OperationVariants.Get_Individual
    conditions: Optional[List[Tuple[str, Any]]] = None
    check_deleted: bool = False


class GetRecursiveOperation(BaseModel):
    table: str
    uuid: str
    user_id: int
    type: Literal[OperationVariants.Get_Recursive] = OperationVariants.Get_Recursive
    conditions: Optional[List[Tuple[str, Any]]] = None
    check_deleted: bool = False
    break_point: Optional[ModelType] = None


class HardDeleteOperation(BaseModel):
    table: str
    deletion_targets: List[Tuple[str, int]]  # Each tuple contains a uuid, user_id in that order
    type: Literal[OperationVariants.Hard_Delete] = OperationVariants.Hard_Delete


Operations = Union[SetOperation, ListInsertOperation, ListRemoveOperation, GetIndividualOperation,
                   GetRecursiveOperation, HardDeleteOperation]


def parse_operation(data: dict) -> Operations:
    operation_type = data.get('type')

    if operation_type == OperationVariants.Set.value:
        return SetOperation(**data)
    elif operation_type == OperationVariants.List_Insert.value:
        return ListInsertOperation(**data)
    elif operation_type == OperationVariants.List_Remove.value:
        return ListRemoveOperation(**data)
    elif operation_type == OperationVariants.Get_Individual.value:
        return GetIndividualOperation(**data)
    elif operation_type == OperationVariants.Get_Recursive.value:
        return GetRecursiveOperation(**data)
    elif operation_type == OperationVariants.Hard_Delete.value:
        return HardDeleteOperation(**data)
    else:
        raise ValueError(f"Unknown operation type: {operation_type}")
