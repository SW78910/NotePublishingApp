from data_layer.transactions.operations import ComponentCUOperations, SetOperation, ListInsertOperation, \
    ListRemoveOperation, GetIndividualOperation, GetRecursiveOperation, HardDeleteOperation, CreateOperation
from data_layer.record_map.record_map import RecordMap
from data_layer.models.helper_functions.components.base_dal import BaseComponentsDAL
from typing import Any, Union
from data_layer.database import dal


class ComponentCUTransactions:
    """
    A limitation of this class is it assumes that any list will be the end point within
    the nested structure you're accessing.
    """

    def __init__(self, operation: ComponentCUOperations):
        self.operation = operation

    def apply_operation(self) -> RecordMap:
        if isinstance(self.operation, SetOperation):
            return self.apply_set_operation(operation=self.operation)
        elif isinstance(self.operation, ListInsertOperation):
            return self.apply_list_insert_operation(operation=self.operation)
        elif isinstance(self.operation, ListRemoveOperation):
            return self.apply_list_remove_operation(operation=self.operation)
        elif isinstance(self.operation, CreateOperation):
            return self.apply_create_operation(operation=self.operation)
        else:
            raise ValueError(f"Unknown operation: {self.operation}")

    def traverse_nested_structures(self, current_data: dict[Any, Any]) -> Union[dict, list]:
        """
        Navigate through the nested structure, handling both dicts and lists
        """
        for key in self.operation.key[:-1]:
            current_data = current_data.setdefault(key, {})
        return current_data

    def apply_set_operation(self, operation: SetOperation) -> RecordMap:
        """
        This function does 1 of 2 things. If they key field of the operation is empty,
        it creates a new record in the db. If the key field is present, it updates 1 field
        in the db (the field belonging to the key name).
        """
        db = BaseComponentsDAL(session=dal.session(), model=self.operation.table)

        desired_fields = ["user_id", "uuid", operation.key[0]]

        # Check if we're changing deleted to True
        if operation.key[0] == "deleted" and operation.value is True:
            original = db.get_desired_fields_by_user_id_and_uuid(user_id=operation.user_id,
                                                                 uuid=operation.uuid,
                                                                 check_deleted=True, desired_fields=desired_fields)
        else:
            original = db.get_desired_fields_by_user_id_and_uuid(user_id=operation.user_id,
                                                                 uuid=operation.uuid, desired_fields=desired_fields)

        # If key is present, update the existing record.
        original_data = original.schema.model_dump(exclude={'uuid', 'uuid'}, exclude_none=True)

        # Keep a reference to the root of the original data and traverse through it
        current_data = original_data
        current_data = self.traverse_nested_structures(current_data=current_data)

        # Set the new value at the most nested level
        if isinstance(current_data, list):
            raise TypeError(
                f"Cannot set a value on a list at key '{operation.key[-1]}'. Expected a dictionary.")
        else:
            current_data[operation.key[-1]] = operation.value

        # Apply the adjusted cloned data back onto the record map
        original.schema.parent_key = original_data[operation.key[0]]

        # Update the database
        return db.update_from_record_map(original)

    def apply_list_insert_operation(self, operation: ListInsertOperation):
        """
        This function handles inserting a value into a list within a record.
        It handles different positions for the insert (prepend, append, before, after).
        It also handles cases where the list is nested within a combination of dictionaries and lists.
        """
        db = BaseComponentsDAL(session=dal.session(), model=operation.table)

        # Get the existing record.
        desired_fields = ["user_id", "uuid", operation.key[0]]
        original = db.get_desired_fields_by_user_id_and_uuid(user_id=operation.user_id,
                                                             uuid=operation.uuid, desired_fields=desired_fields)
        original_data = original.schema.model_dump(exclude={'uuid', 'uuid'}, exclude_none=True)

        # Keep a reference to the root of the original data
        current_data = original_data
        current_data = self.traverse_nested_structures(current_data=current_data)

        # list_field is a pointer to the list in the original_data object - doesn't hold the data itself
        list_field = current_data.setdefault(operation.key[-1], [])

        if not isinstance(list_field, list):
            raise ValueError(f"Field {operation.key[-1]} is not a list")

        # Insert the value at the correct position
        if operation.where == "prepend":
            list_field.insert(0, operation.value)
        elif operation.where == "append":
            list_field.append(operation.value)
        elif isinstance(operation.where, dict):
            if 'before' in operation.where:
                index = list_field.index(operation.where['before'])
                list_field.insert(index, operation.value)
            elif 'after' in operation.where:
                index = list_field.index(operation.where['after'])
                list_field.insert(index + 1, operation.value)

        # Update original record map with original
        original.schema.parent_key = original_data[operation.key[0]]

        # Update the record in the database
        return db.update_from_record_map(original)

    def apply_list_remove_operation(self, operation: ListRemoveOperation) -> RecordMap:
        """
        This function handles removing a value from a list within a record.
        It also handles cases where the list is nested within a combination of dictionaries and lists.
        """
        db = BaseComponentsDAL(session=dal.session(), model=operation.table)

        # Get the existing record.
        desired_fields = ["user_id", "uuid", operation.key[0]]
        original = db.get_desired_fields_by_user_id_and_uuid(user_id=operation.user_id,
                                                             uuid=operation.uuid, desired_fields=desired_fields)
        original_data = original.schema.model_dump(exclude={'uuid', 'uuid'}, exclude_none=True)

        # Keep a reference to the root of the original data
        current_data = original_data
        current_data = self.traverse_nested_structures(current_data=current_data)

        # Access the list field
        list_field = current_data.get(operation.key[-1], [])

        if not isinstance(list_field, list):
            raise ValueError(f"Field {operation.key[-1]} is not a list")

        # Attempt to remove the value from the list
        try:
            list_field.remove(operation.value)
        except ValueError:
            raise ValueError(f"Value {operation.value} not found in the list")

        # Update original record map with original
        original.schema.parent_key = original_data[operation.key[0]]

        # Update the record in the database
        return db.update_from_record_map(original)

    def apply_create_operation(self, operation: CreateOperation) -> RecordMap:
        db = BaseComponentsDAL(session=dal.session(), model=operation.child.table)

        child_record_map = RecordMap(model=db.model.value)
        child_record_map.populate(data=operation.child.child.model_dump(), operation_type="create")
        new_child_record_map = db.create(child_record_map, commit=False)

        self.apply_list_insert_operation(operation=operation.parent)

        return new_child_record_map

