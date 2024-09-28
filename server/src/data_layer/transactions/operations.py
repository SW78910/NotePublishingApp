from typing import Any, List, Union, Literal, Optional, Tuple, Dict
from pydantic import BaseModel
from enum import Enum
from data_layer.models.helper_functions.components.model_mapping import ModelType
from data_layer.schemas.components.models.model_schema_mapping import CreateSchemas


class OperationVariants(Enum):
    Create = "create"
    Set = "set"
    ListInsert = "list_insert"
    ListRemove = "list_remove"
    GetIndividual = "get_individual"
    GetRecursive = "get_recursive"
    HardDelete = "hard_delete"

    @classmethod
    def instantiate_enum(cls, operation_type: str) -> 'OperationVariants':
        if operation_type.upper() == "SET":
            return cls.Set
        elif operation_type.upper() == "LIST_INSERT":
            return cls.ListInsert
        elif operation_type.upper() == "LIST_REMOVE":
            return cls.ListRemove
        elif operation_type.upper() == "GET_INDIVIDUAL":
            return cls.GetIndividual
        elif operation_type.upper() == "GET_RECURSIVE":
            return cls.GetRecursive
        elif operation_type.upper() == "HARD_DELETE":
            return cls.HardDelete
        else:
            raise ValueError(f"'{operation_type}' is not a valid operation type.")


class BaseUpdateOperation(BaseModel):
    table: str
    uuid: str
    user_id: int
    key: List[str]
    value: Any

    class Config:
        extra = "forbid"


class SetOperation(BaseUpdateOperation):
    type: Literal[OperationVariants.Set] = OperationVariants.Set


class ListInsertOperation(BaseUpdateOperation):
    where: Union[Literal["prepend", "append"], dict]
    type: Literal[OperationVariants.ListInsert] = OperationVariants.ListInsert


class ListRemoveOperation(BaseUpdateOperation):
    type: Literal[OperationVariants.ListRemove] = OperationVariants.ListRemove


class BaseOperationGeneric(BaseModel):
    class Config:
        extra = "forbid"


class ChildCreateOperation(BaseOperationGeneric):
    table: str
    child: CreateSchemas


class CreateOperation(BaseOperationGeneric):
    child: ChildCreateOperation
    parent: ListInsertOperation


class GetIndividualOperation(BaseOperationGeneric):
    table: str
    uuid: str
    user_id: int
    type: Literal[OperationVariants.GetIndividual] = OperationVariants.GetIndividual
    conditions: Optional[List[Tuple[str, Any]]] = None
    check_deleted: bool = False


class GetRecursiveOperation(BaseOperationGeneric):
    table: str
    uuid: str
    user_id: int
    type: Literal[OperationVariants.GetRecursive] = OperationVariants.GetRecursive
    conditions: Optional[List[Tuple[str, Any]]] = None
    check_deleted: bool = False
    break_point: Optional[ModelType] = None


class HardDeleteOperation(BaseOperationGeneric):
    table: str
    deletion_targets: List[Tuple[str, int]]  # Each tuple contains a uuid, user_id in that order
    type: Literal[OperationVariants.HardDelete] = OperationVariants.HardDelete


ComponentCUOperations = Union[CreateOperation, SetOperation, ListInsertOperation, ListRemoveOperation]


Operations = Union[CreateOperation, SetOperation, ListInsertOperation, ListRemoveOperation, GetIndividualOperation,
                   GetRecursiveOperation, HardDeleteOperation]


def parse_operation(data: dict) -> Operations:
    operation_type = data.get('type')

    if operation_type == OperationVariants.Set.value:
        return SetOperation(**data)
    elif operation_type == OperationVariants.ListInsert.value:
        return ListInsertOperation(**data)
    elif operation_type == OperationVariants.ListRemove.value:
        return ListRemoveOperation(**data)
    elif operation_type == OperationVariants.Create.value:
        return CreateOperation(**data)
    elif operation_type == OperationVariants.GetIndividual.value:
        return GetIndividualOperation(**data)
    elif operation_type == OperationVariants.GetRecursive.value:
        return GetRecursiveOperation(**data)
    elif operation_type == OperationVariants.HardDelete.value:
        return HardDeleteOperation(**data)
    else:
        raise ValueError(f"Unknown operation type: {operation_type}")
