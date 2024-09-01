from typing import Any, List, Union, Literal
from dataclasses import dataclass
from enum import Enum


class OperationType(Enum):
    SET = "set"
    LIST_INSERT = "listInsert"
    LIST_REMOVE = "listRemove"


@dataclass
class BaseOperation:
    type: OperationType
    table: str
    id: str
    key: List[str]
    value: Any


@dataclass
class SetOperation(BaseOperation):
    type: Literal[OperationType.SET] = OperationType.SET


@dataclass
class ListInsertOperation(BaseOperation):
    where: Union[Literal["prepend", "append"], dict]
    type: Literal[OperationType.LIST_INSERT] = OperationType.LIST_INSERT


@dataclass
class ListRemoveOperation(BaseOperation):
    type: Literal[OperationType.LIST_REMOVE] = OperationType.LIST_REMOVE


Operation = Union[SetOperation, ListInsertOperation, ListRemoveOperation]
