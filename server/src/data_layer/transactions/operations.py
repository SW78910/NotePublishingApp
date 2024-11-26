"""This file defines our operations. Note - the validators mean use model_validate when creating all these
schemas."""
from typing import Any, List, Union, Literal, Optional, Tuple, Dict
from pydantic import BaseModel, field_validator, conlist, model_validator, ValidationInfo
from enum import Enum
from data_layer.models.helper_functions.components.core_models.model_mapping import ModelType
from data_layer.schemas.components.models.models import CreateBlockSchema, CreateCardSchema, CreatePageSchema, \
    CreateSpaceSchema, CreateSiteSchema
from datetime import datetime, timezone, timedelta
import logging


class OperationVariants(Enum):
    """
    This enum holds all our operation types.
    """
    Create = "create"
    Set = "set"
    ListInsert = "list_insert"
    ListRemove = "list_remove"
    GetIndividual = "get_individual"
    GetRecursive = "get_recursive"
    GetAllConditions = "get_all_conditions"
    GetDeletedInSpace = "get_deleted_in_space"
    UndeleteRecursive = "undelete_recursive"
    DeleteRecursive = "delete_recursive"
    HardDelete = "hard_delete"

    @classmethod
    def instantiate_enum(cls, operation_type: str) -> 'OperationVariants':
        """
        Instantiates the enum.
        """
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
        elif operation_type.upper() == "GET_ALL_CONDITIONS":
            return cls.GetAllConditions
        elif operation_type.upper() == "GET_DELETED_IN_SPACE":
            return cls.GetDeletedInSpace
        elif operation_type.upper() == "UNDELETE_RECURSIVE":
            return cls.UndeleteRecursive
        elif operation_type.upper() == "DELETE_RECURSIVE":
            return cls.DeleteRecursive
        elif operation_type.upper() == "HARD_DELETE":
            return cls.HardDelete
        else:
            raise ValueError(f"'{operation_type}' is not a valid operation type.")


class BaseUpdateOperation(BaseModel):
    """
    This is our base update operation. One crucial thing to note about the way my update operations are handled in the
    TransactionManager is they assume lists are the end point of the nested structure we traverse through. This is fine
    for now, as the only list is children. But in the future if mid-way through a deep structure like properties we
    have lists, we may need to adjust the way these transactions work.
    """
    table: str
    uuid: str  # Uuid created in the frontend - for all operations
    user_id: int
    key: conlist(str, min_length=1)
    value: Any

    class Config:
        extra = "forbid"

    @field_validator('key')
    def key_not_deleted(cls, v):
        """
        Validator for our update operations on the 'key' field.
        """
        if v[0] in ["deleted", "deleted_at", "deleted_by_parent"]:
            raise ValueError("You cannot modify deleted fields through update operations.")
        if v[0] == "version":
            raise ValueError("You cannot modify the version through update operations.")
        return v

    @model_validator(mode='before')
    def set_user_id(cls, data: Dict[str, Any], info: ValidationInfo):
        """
        Validator for setting the user id. The user id is passed into our parse post operation method, which passes
        it in as context when defining the pydantic model.
        """
        context = info.context
        user_id = context.get("user_id")

        if not user_id:
            raise ValueError("No user id found within validation context on update operation.")

        if "user_id" not in data:
            data["user_id"] = user_id
        else:
            raise ValueError("User ID should be set in the update operation validation, not before.")
        return data


class SetOperation(BaseUpdateOperation):
    """
    Defines our set operation.
    """
    type: Literal[OperationVariants.Set]


class ListInsertOperation(BaseUpdateOperation):
    """
    Defines the list insert operation.
    """
    where: Union[Literal["prepend", "append"], Dict[Literal["before", "after"], str]]
    type: Literal[OperationVariants.ListInsert]


class ListRemoveOperation(BaseUpdateOperation):
    """
    Defines the list remove operation.
    """
    type: Literal[OperationVariants.ListRemove]


class BaseOperationGeneric(BaseModel):
    """
    Base model for our other operations.
    """
    class Config:
        extra = "forbid"


class ChildCreateOperation(BaseOperationGeneric):
    """
    Model representing creating a child.
    """
    table: str
    uuid: str
    child: Any

    @model_validator(mode="after")
    def validate_child_based_on_table(self):
        """
        Validator for the ChildCreateOperation. Depending on the table in our ChildCreateOperation model, we validate
        the value of child against the correct schema.
        """
        table_schema_mapping = {
            "block": CreateBlockSchema,
            "card": CreateCardSchema,
            "page": CreatePageSchema,
            "space": CreateSpaceSchema
        }

        if self.table == "site":
            raise ValueError(f"Can't create site through the create operation.")

        schema_class = table_schema_mapping.get(self.table)
        if not schema_class:
            raise ValueError(f"Invalid table name: {self.table}")

        try:
            if isinstance(self.child, dict):
                validated_child = schema_class.model_validate(self.child)
            else:
                raise ValueError(f"Child must be a dict or an instance of {schema_class.__name__}")

            self.child = validated_child
        except ValueError as e:
            raise ValueError(f"Invalid child data for {self.table}: {str(e)}")

        if self.uuid != self.child.uuid:
            raise ValueError(f"uuid at root of ChildCreateOp - {self.uuid} != uuid within child of ChildCreateOp "
                             f"- {self.child.uuid}")

        return self


class CreateOperation(BaseOperationGeneric):
    """
    Model for creating a component. Holds the child to create and the parent to update the children field of.
    """
    child: ChildCreateOperation
    parent: ListInsertOperation
    type: Literal[OperationVariants.Create]

    @field_validator('parent')
    def validate_parent_key(cls, v):
        """
        Validator on the children field of parent.
        """
        if not v.key or v.key != ["children"]:
            raise ValueError("The first element of 'key' in parent ListInsertOperation must be 'children'")
        return v

    @model_validator(mode='before')
    def set_nested_user_ids(cls, data: Dict[str, Any], info: ValidationInfo):
        """
        Validator for setting the user id. The user id is passed into our parse post operation method, which passes
        it in as context when defining the pydantic model.

        We also set the operation ID of the parent based on the operation ID of the whole operation.
        """
        context = info.context
        user_id = context.get("user_id")

        if not user_id:
            raise ValueError("No user id found within validation context on create operation.")

        if "user_id" not in data["child"]["child"]:
            data["child"]["child"]["user_id"] = user_id
        else:
            raise ValueError("Child user id should be set in operation validation, not before.")

        return data

    @model_validator(mode='after')
    def validate_operation_concurrency(self):
        """
        Validates correct concurrency between child and parent across various fields.
        """
        child_model = ModelType.instantiate_enum(table_type=self.child.table)

        if child_model == ModelType.BLOCK:
            if ModelType.instantiate_enum(table_type=self.parent.table) not in child_model.get_parent_model():
                raise ValueError(f"Child Model - {self.child.table} isn't the correct child of "
                                 f"Parent Model - {self.parent.table}")
            elif self.child.child.parent_block_uuid != self.parent.uuid and self.child.child.parent_card_uuid != self.parent.uuid:
                raise ValueError(f"The parent uuid of the block object doesn't match the uuid of the parent that "
                                 f"we're updating the children field on - {self.parent.uuid}.")
        else:
            if self.child.child.parent_uuid != self.parent.uuid:
                raise ValueError(f"The parent uuid of the created object - {self.child.child.parent_uuid} doesn't "
                                 f"match the uuid of the parent that we're updating the children field on - {self.parent.uuid}.")
            elif child_model.get_parent_model() != ModelType.instantiate_enum(table_type=self.parent.table):
                raise ValueError(f"Child Model - {self.child.table} isn't the correct child of "
                                 f"Parent Model - {self.parent.table}")

        if self.child.child.user_id != self.parent.user_id:
            raise ValueError(f"user_id - {self.child.child.user_id} for the child and user id - {self.parent.user_id} "
                             f"for the parent within the CreateOperation updates doesn't match.")
        elif self.child.child.uuid != self.parent.value:
            raise ValueError(f"The value to be inserted into the parent's children field - {self.child.child.uuid} "
                             f"doesn't equal the uuid of the child - {self.parent.value}.")

        return self


class GetIndividualOperation(BaseOperationGeneric):
    """
    Operation for getting an individual component.
    """
    table: str
    uuid: str
    user_id: int
    conditions: Optional[List[Tuple[str, Any]]] = None
    type: Literal[OperationVariants.GetIndividual]


class GetRecursiveOperation(BaseOperationGeneric):
    """
    Operation for getting recursively.
    """
    start_point: str
    uuid: str
    user_id: int
    break_point: Optional[ModelType] = None
    type: Literal[OperationVariants.GetRecursive]

    @field_validator('break_point', mode='before')
    def validate_break_point(cls, v):
        """
        Validates the break point is a valid table and sets it as a ModelType.
        """
        if v is None:
            return v
        try:
            return ModelType.instantiate_enum(table_type=v)
        except ValueError as e:
            raise ValueError(f"Invalid break_point value: {str(e)}") from e

    @model_validator(mode="after")
    def validate_break_point_logic(self):
        """
        Extra validators on the break point.
        """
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


class GetAllConditionsOperation(BaseOperationGeneric):
    """
    Operation for getting all components for given conditions. The conditions should contain all necessary information
    other than user_id. This is set manually in the endpoint from the JWT
    """
    table: str
    conditions: conlist(tuple, min_length=1)
    type: Literal[OperationVariants.GetAllConditions]

    @model_validator(mode='after')
    def validate_user_id(self):
        for condition in self.conditions:
            if condition[0] == "user_id":
                raise ValueError("user_id shouldn't be set in conditions manually.")

        return self


class GetDeletedInSpaceOperation(BaseOperationGeneric):
    """
    Operation for getting the trash for a user within a given space.
    """
    user_id: int
    space_uuid: str
    type: Literal[OperationVariants.GetDeletedInSpace]


class UndeleteRecursiveOperation(BaseOperationGeneric):
    """
    Operation for recursively undeleting items that were previously soft deleted.
    """
    start_table: str
    uuid: str
    user_id: int
    type: Literal[OperationVariants.UndeleteRecursive]

    @model_validator(mode='before')
    def set_user_id(cls, data: Dict[str, Any], info: ValidationInfo):
        """
        Validator for setting the user id. The user id is passed into our parse post operation method, which passes
        it in as context when defining the pydantic model.
        """
        context = info.context
        user_id = context.get("user_id")

        if not user_id:
            raise ValueError("No user id found within validation context on undelete operation.")

        if "user_id" not in data:
            data["user_id"] = user_id
        else:
            raise ValueError("User ID should be set in the undelete operation validation, not before.")

        return data


class DeleteRecursiveOperation(BaseOperationGeneric):
    """
    Operation for (soft) deleting recursively.
    """
    start_table: str
    uuid: str
    user_id: int
    deletion_time: datetime
    type: Literal[OperationVariants.DeleteRecursive]

    @model_validator(mode='before')
    def set_user_id(cls, data: Dict[str, Any], info: ValidationInfo):
        """
        Validator for setting the user id. The user id is passed into our parse post operation method, which passes
        it in as context when defining the pydantic model.
        """
        context = info.context
        user_id = context.get("user_id")

        if not user_id:
            raise ValueError("No user id found within validation context on delete recursive operation.")

        if "user_id" not in data:
            data["user_id"] = user_id
        else:
            raise ValueError("User ID should be set in the delete recursive operation validation, not before.")

        return data

    @field_validator("deletion_time")
    def validate_datetime_fields(cls, v: datetime) -> datetime:
        """
        Validates the deletion_time field is in UTC timezone.
        """
        # Check if datetime is timezone-aware
        if v.tzinfo is None or v.tzinfo.utcoffset(v) is None:
            raise ValueError("All datetime fields must be timezone-aware and in UTC")
        # Check if the datetime is in UTC
        if v.utcoffset() != timedelta(0):
            raise ValueError("All datetime fields must be in UTC")
        return v


class HardDeleteOperation(BaseOperationGeneric):
    """
    Operation for hard deleting.
    """
    table: str
    uuid: str
    user_id: int
    type: Literal[OperationVariants.HardDelete]

    @model_validator(mode='before')
    def set_user_id(cls, data: Dict[str, Any], info: ValidationInfo):
        """
        Validator for setting the user id. The user id is passed into our parse post operation method, which passes
        it in as context when defining the pydantic model.
        """
        context = info.context
        user_id = context.get("user_id")

        if not user_id:
            raise ValueError("No user id found within validation context on delete recursive operation.")

        if "user_id" not in data:
            data["user_id"] = user_id
        else:
            raise ValueError("User ID should be set in the delete recursive operation validation, not before.")

        return data

    @model_validator(mode='after')
    def validate_not_site(self):
        """
        This validator checks we aren't trying to delete site.
        """
        if self.table == "site":
            raise ValueError(f"Can't hard delete site.")
        return self


ComponentPostOperations = Union[CreateOperation, SetOperation, ListInsertOperation, ListRemoveOperation,
                                UndeleteRecursiveOperation, DeleteRecursiveOperation, HardDeleteOperation]

Operations = Union[CreateOperation, SetOperation, ListInsertOperation, ListRemoveOperation, GetIndividualOperation,
                   GetRecursiveOperation, GetDeletedInSpaceOperation, GetAllConditionsOperation,
                   UndeleteRecursiveOperation, DeleteRecursiveOperation, HardDeleteOperation]


class IncomingTransaction(BaseModel):
    """
    Incoming transaction.
    """
    class Config:
        extra = "forbid"

    txId: str
    operations: conlist(dict[str, Any], min_length=1)


def parse_get_operation(data: dict) -> Operations:
    """
    Method that takes in a dict and returns the correct get operation type. Also sets the type field to be
    an OperationVariant enum.
    """
    operation_type = data.get('type')
    data["type"] = OperationVariants.instantiate_enum(operation_type=operation_type)

    if operation_type == OperationVariants.GetIndividual.value:
        return GetIndividualOperation.model_validate(data)
    elif operation_type == OperationVariants.GetRecursive.value:
        return GetRecursiveOperation.model_validate(data)
    elif operation_type == OperationVariants.GetAllConditions.value:
        return GetAllConditionsOperation.model_validate(data)
    elif operation_type == OperationVariants.GetDeletedInSpace.value:
        return GetDeletedInSpaceOperation.model_validate(data)
    else:
        raise ValueError(f"Unknown get operation type: {operation_type}")


def parse_post_operation_list(incoming_transaction: IncomingTransaction, user_id: int) -> dict[str, [str, List[ComponentPostOperations]]]:
    """
    Takes in a list of dicts and converts them to be a list of the correct operation types. Sets user id and passes
    it into each operation too.
    """
    converted_operations = []

    for operation in incoming_transaction.operations:
        if operation["type"] == OperationVariants.Create.value:
            operation["parent"]["type"] = OperationVariants.instantiate_enum(operation_type=operation["parent"]["type"])

        operation_type = operation.get('type')
        operation["type"] = OperationVariants.instantiate_enum(operation_type=operation_type)

        context = {"user_id": user_id}

        if operation_type == OperationVariants.Set.value:
            operation = SetOperation.model_validate(operation, context=context)
            converted_operations.append(operation)
        elif operation_type == OperationVariants.ListInsert.value:
            operation = ListInsertOperation.model_validate(operation, context=context)
            converted_operations.append(operation)
        elif operation_type == OperationVariants.ListRemove.value:
            operation = ListRemoveOperation.model_validate(operation, context=context)
            converted_operations.append(operation)
        elif operation_type == OperationVariants.Create.value:
            operation = CreateOperation.model_validate(operation, context=context)
            converted_operations.append(operation)
        elif operation_type == OperationVariants.UndeleteRecursive.value:
            operation = UndeleteRecursiveOperation.model_validate(operation, context=context)
            converted_operations.append(operation)
        elif operation_type == OperationVariants.DeleteRecursive.value:
            operation = DeleteRecursiveOperation.model_validate(operation, context=context)
            converted_operations.append(operation)
        elif operation_type == OperationVariants.HardDelete.value:
            operation = HardDeleteOperation.model_validate(operation, context=context)
            converted_operations.append(operation)
        else:
            raise ValueError(f"Unknown post operation type: {operation_type}")

    new_transaction_dict = {
        "txId": incoming_transaction.txId,
        "operations": converted_operations
    }
    return new_transaction_dict

