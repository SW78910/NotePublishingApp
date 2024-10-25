from typing import Any, List, Union, Literal, Optional, Tuple
from pydantic import BaseModel, field_validator, conlist, model_validator
from enum import Enum
from data_layer.models.helper_functions.components.core_models.model_mapping import ModelType
from data_layer.schemas.components.models.models import CreateBlockSchema, CreateCardSchema, CreatePageSchema, CreateSpaceSchema, CreateSiteSchema
from datetime import datetime


class OperationVariants(Enum):
    Create = "create"
    Set = "set"
    ListInsert = "list_insert"
    ListRemove = "list_remove"
    GetIndividual = "get_individual"
    GetRecursive = "get_recursive"
    GetDeleted = "get_deleted"
    UndeleteRecursive = "undelete_recursive"
    DeleteRecursive = "delete_recursive"
    # HardDelete = "hard_delete"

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
        elif operation_type.upper() == "GET_DELETED":
            return cls.GetDeleted
        elif operation_type.upper() == "UNDELETE_RECURSIVE":
            return cls.UndeleteRecursive
        elif operation_type.upper() == "DELETE_RECURSIVE":
            return cls.DeleteRecursive
        # elif operation_type.upper() == "HARD_DELETE":
        #     return cls.HardDelete
        else:
            raise ValueError(f"'{operation_type}' is not a valid operation type.")


class BaseUpdateOperation(BaseModel):
    table: str
    uuid: str
    user_id: int
    key: conlist(str, min_length=1)
    value: Any

    class Config:
        extra = "forbid"

    @field_validator('key')
    def key_not_deleted(cls, v):
        if v[0] == "deleted" or v[0] == "deleted_at":
            raise ValueError("The first element of 'key' cannot be 'deleted' or 'deleted_at'")
        return v


class SetOperation(BaseUpdateOperation):
    type: Literal[OperationVariants.Set]


class ListInsertOperation(BaseUpdateOperation):
    where: Union[Literal["prepend", "append"]]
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
    type: Literal[OperationVariants.Create]

    @field_validator('parent')
    def validate_parent_key(cls, v):
        if not v.key or v.key[0] != "children":
            raise ValueError("The first element of 'key' in parent ListInsertOperation must be 'children'")
        return v


class GetIndividualOperation(BaseOperationGeneric):
    table: str
    uuid: str
    user_id: int
    conditions: Optional[List[Tuple[str, Any]]] = None
    type: Literal[OperationVariants.GetIndividual]


class GetRecursiveOperation(BaseOperationGeneric):
    start_point: str
    uuid: str
    user_id: int
    break_point: Optional[ModelType] = None
    type: Literal[OperationVariants.GetRecursive]

    @field_validator('break_point', mode='before')
    def validate_break_point(cls, v):
        if v is None:
            return v
        try:
            return ModelType.instantiate_enum(table_type=v)
        except ValueError as e:
            raise ValueError(f"Invalid break_point value: {str(e)}") from e

    @model_validator(mode="after")
    def validate_break_point_logic(self):
        if self.break_point is None:
            return self

        if self.break_point == ModelType.SITE or self.break_point == ModelType.BLOCK:
            raise ValueError("break_point cannot be 'site' or 'block'")

        hierarchy = [
            ModelType.SITE.to_str(),
            ModelType.SPACE.to_str(),
            ModelType.PAGE.to_str(),
            ModelType.CARD.to_str(),
            ModelType.BLOCK.to_str()
        ]

        start_index = hierarchy.index(self.start_point)
        break_index = hierarchy.index(self.break_point.to_str())

        if break_index < start_index:
            raise ValueError("break_point cannot be higher than start_point in hierarchy")

        return self


class GetDeletedOperation(BaseOperationGeneric):
    user_id: int
    type: Literal[OperationVariants.GetDeleted]


class UndeleteRecursiveOperation(BaseOperationGeneric):
    start_table: str
    uuid: str
    user_id: int
    type: Literal[OperationVariants.UndeleteRecursive]


class DeleteRecursiveOperation(BaseOperationGeneric):
    start_table: str
    uuid: str
    user_id: int
    deletion_time: datetime
    type: Literal[OperationVariants.DeleteRecursive]


# class HardDeleteOperation(BaseOperationGeneric):
#     start_point: str
#     deletion_targets: conlist(Tuple[str, int], min_length=1)  # Each tuple contains the uuid, user_id in that order
#     type: Literal[OperationVariants.HardDelete]


ComponentPostOperations = Union[CreateOperation, SetOperation, ListInsertOperation, ListRemoveOperation,
                                UndeleteRecursiveOperation, DeleteRecursiveOperation]


Operations = Union[CreateOperation, SetOperation, ListInsertOperation, ListRemoveOperation, GetIndividualOperation,
                   GetRecursiveOperation, GetDeletedOperation, UndeleteRecursiveOperation, DeleteRecursiveOperation]


def parse_operation(data: dict) -> Operations:
    if data["type"] == OperationVariants.Create.value:
        data["parent"]["type"] = OperationVariants.instantiate_enum(operation_type=data["parent"]["type"])

    operation_type = data.get('type')
    data["type"] = OperationVariants.instantiate_enum(operation_type=operation_type)

    if operation_type == OperationVariants.Set.value:
        return SetOperation.model_validate(data)
    elif operation_type == OperationVariants.ListInsert.value:
        return ListInsertOperation.model_validate(data)
    elif operation_type == OperationVariants.ListRemove.value:
        return ListRemoveOperation.model_validate(data)
    elif operation_type == OperationVariants.Create.value:
        return CreateOperation.model_validate(data)
    elif operation_type == OperationVariants.GetIndividual.value:
        return GetIndividualOperation.model_validate(data)
    elif operation_type == OperationVariants.GetRecursive.value:
        return GetRecursiveOperation.model_validate(data)
    elif operation_type == OperationVariants.GetDeleted.value:
        return GetDeletedOperation.model_validate(data)
    elif operation_type == OperationVariants.UndeleteRecursive.value:
        return UndeleteRecursiveOperation.model_validate(data)
    elif operation_type == OperationVariants.DeleteRecursive.value:
        return DeleteRecursiveOperation.model_validate(data)
    # elif operation_type == OperationVariants.HardDelete.value:
    #     return HardDeleteOperation.model_validate(data)
    else:
        raise ValueError(f"Unknown operation type: {operation_type}")
