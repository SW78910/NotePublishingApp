from typing import Any, List, Union, Literal
from dataclasses import dataclass
from enum import Enum


class OperationVariants(Enum):
    Set = "set"
    List_Insert = "listInsert"
    List_Remove = "listRemove"


@dataclass
class BaseOperation:
    type: OperationVariants
    table: str
    uuid: str
    key: List[str]
    value: Any


@dataclass
class SetOperation(BaseOperation):
    type: Literal[OperationVariants.Set] = OperationVariants.Set


@dataclass
class ListInsertOperation(BaseOperation):
    where: Union[Literal["prepend", "append"], dict]
    type: Literal[OperationVariants.List_Insert] = OperationVariants.List_Insert


@dataclass
class ListRemoveOperation(BaseOperation):
    type: Literal[OperationVariants.List_Remove] = OperationVariants.List_Remove


Operation = Union[SetOperation, ListInsertOperation, ListRemoveOperation]
