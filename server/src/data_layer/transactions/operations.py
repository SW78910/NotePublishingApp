from typing import Any, List, Union, Literal, Optional, Tuple, Dict
from pydantic import BaseModel, field_validator, conlist, model_validator
from enum import Enum
from data_layer.models.helper_functions.components.model_mapping import ModelType
from data_layer.schemas.components.models.model_schema_mapping import CreateSchemas
from data_layer.schemas.components.models.models import CreateBlockSchema, CreateCardSchema, CreatePageSchema, CreateSpaceSchema, CreateSiteSchema


class OperationVariants(Enum):
    Create = "create"
    Set = "set"
    ListInsert = "list_insert"
    ListRemove = "list_remove"
    GetIndividual = "get_individual"
    GetRecursive = "get_recursive"
    SoftDelete = "soft_delete"
    HardDelete = "hard_delete"

    @classmethod
    def instantiate_enum(cls, operation_type: str) -> 'OperationVariants':
        if operation_type.upper() == "CREATE":
            return cls.Create
        elif operation_type.upper() == "SET":
            return cls.Set
        elif operation_type.upper() == "LIST_INSERT":
            return cls.ListInsert
        elif operation_type.upper() == "LIST_REMOVE":
            return cls.ListRemove
        elif operation_type.upper() == "GET_INDIVIDUAL":
            return cls.GetIndividual
        elif operation_type.upper() == "GET_RECURSIVE":
            return cls.GetRecursive
        elif operation_type.upper() == "SOFT_DELETE":
            return cls.SoftDelete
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

    @field_validator('key')
    def key_not_deleted(cls, v):
        if v and v[0] == "deleted":
            raise ValueError("The first element of 'key' cannot be 'deleted'")
        return v


class SetOperation(BaseUpdateOperation):
    type: Literal[OperationVariants.Set]


class ListInsertOperation(BaseUpdateOperation):
    where: Union[Literal["prepend", "append"], dict]
    type: Literal[OperationVariants.ListInsert]


class ListRemoveOperation(BaseUpdateOperation):
    type: Literal[OperationVariants.ListRemove]


class BaseOperationGeneric(BaseModel):
    class Config:
        extra = "forbid"


class ChildCreateOperation(BaseOperationGeneric):
    table: str
    child: Any

    @model_validator(mode="after")
    def validate_child_based_on_table(self):
        table_schema_mapping = {
            "block": CreateBlockSchema,
            "card": CreateCardSchema,
            "page": CreatePageSchema,
            "space": CreateSpaceSchema,
            "site": CreateSiteSchema,
        }

        schema_class = table_schema_mapping.get(self.table)
        if not schema_class:
            raise ValueError(f"Invalid table name: {self.table}")

        try:
            if isinstance(self.child, dict):
                validated_child = schema_class.model_validate(self.child)
            elif isinstance(self.child, schema_class):
                validated_child = self.child
            else:
                raise ValueError(f"Child must be a dict or an instance of {schema_class.__name__}")

            self.child = validated_child
        except ValueError as e:
            raise ValueError(f"Invalid child data for {self.table}: {str(e)}")

        return self


class CreateOperation(BaseOperationGeneric):
    child: ChildCreateOperation
    parent: ListInsertOperation

    @field_validator('parent')
    def validate_parent_key(cls, v):
        if not v.key or v.key[0] != "children":
            raise ValueError("The first element of 'key' in parent ListInsertOperation must be 'children'")
        return v


class GetIndividualOperation(BaseOperationGeneric):
    table: str
    uuid: str
    user_id: int
    type: Literal[OperationVariants.GetIndividual]
    check_deleted: bool = False


class GetRecursiveOperation(BaseOperationGeneric):
    table: str
    uuid: str
    user_id: int
    type: Literal[OperationVariants.GetRecursive]
    check_deleted: bool = False
    break_point: Optional[ModelType] = None


class SoftDeleteOperation(BaseOperationGeneric):
    table: str
    uuid: str
    user_id: int
    type: Literal[OperationVariants.SoftDelete]


class HardDeleteOperation(BaseOperationGeneric):
    table: str
    deletion_targets: conlist(Tuple[str, int], min_length=1)  # Each tuple contains the uuid, user_id in that order
    type: Literal[OperationVariants.HardDelete]


ComponentPostOperations = Union[CreateOperation, SetOperation, ListInsertOperation, ListRemoveOperation,
                                SoftDeleteOperation, HardDeleteOperation]


Operations = Union[CreateOperation, SetOperation, ListInsertOperation, ListRemoveOperation, GetIndividualOperation,
                   GetRecursiveOperation, SoftDeleteOperation, HardDeleteOperation]


def parse_operation(data: dict) -> Operations:
    operation_type = data.get('type')
    data["type"] = OperationVariants.instantiate_enum(operation_type=operation_type)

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
    elif operation_type == OperationVariants.SoftDelete.value:
        return SoftDeleteOperation(**data)
    elif operation_type == OperationVariants.HardDelete.value:
        return HardDeleteOperation(**data)
    else:
        raise ValueError(f"Unknown operation type: {operation_type}")
