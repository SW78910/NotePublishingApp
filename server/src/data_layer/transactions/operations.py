from typing import Any, List, Union, Literal
from pydantic import BaseModel
from enum import Enum


class OperationVariants(Enum):
    Set = "set"
    List_Insert = "listInsert"
    List_Remove = "listRemove"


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


Operation = Union[SetOperation, ListInsertOperation, ListRemoveOperation]


def parse_operation(data: dict) -> Operation:
    operation_type = data.get('type')
    if operation_type == OperationVariants.Set:
        return SetOperation(**data)
    elif operation_type == OperationVariants.List_Insert:
        return ListInsertOperation(**data)
    elif operation_type == OperationVariants.List_Remove:
        return ListRemoveOperation(**data)
    else:
        raise ValueError(f"Unknown operation type: {operation_type}")
