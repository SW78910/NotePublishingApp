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