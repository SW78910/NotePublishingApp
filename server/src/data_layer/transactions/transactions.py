from data_layer.transactions.operations import Operation, SetOperation, ListInsertOperation, \
    ListRemoveOperation
from data_layer.record_map.record_map import RecordMap
from data_layer.models.helper_functions.components.base_dal import BaseComponentsDAL
from typing import Any, Union
from data_layer.database import dal


class Transactions:
    """
    A limitation of this class is it assumes that any list will be the end point within
    the nested structure you're accessing.
    """

    def __init__(self, operation: Operation):
        self.operation = operation

    def apply_operation(self) -> RecordMap:
        if isinstance(self.operation, SetOperation):
            return self.apply_set_operation()
        elif isinstance(self.operation, ListInsertOperation):
            return self.apply_list_insert_operation()
        elif isinstance(self.operation, ListRemoveOperation):
            return self.apply_list_remove_operation()
        else:
            raise ValueError(f"Unknown operation: {self.operation}")

    def traverse_nested_structures(self, current_data: dict[Any, Any]) -> Union[dict, list]:
        """
        Navigate through the nested structure, handling both dicts and lists
        """
        for key in self.operation.key[:-1]:
            current_data = current_data.setdefault(key, {})
        return current_data

    def apply_set_operation(self) -> RecordMap:
        """
        This function does 1 of 2 things. If they key field of the operation is empty,
        it creates a new record in the db. If the key field is present, it updates 1 field
        in the db (the field belonging to the key name).
        """
        db = BaseComponentsDAL(session=dal.session(), model=self.operation.table)

        if not self.operation.key:
            # If key is empty, create a new record in the database.
            record_map = RecordMap(model=db.model.value)
            record_map.populate(data=self.operation.value, operation_type="create")
            return db.create(record_map)

        desired_fields = [self.operation.key[0]]

        # Check if we're changing deleted to True
        if self.operation.key[0] == "deleted" and self.operation.value is True:
            original = db.get_desired_fields_by_user_id_and_uuid(user_id=self.operation.user_id,
                                                                 uuid=self.operation.uuid,
                                                                 check_deleted=True, desired_fields=desired_fields)
        else:
            original = db.get_desired_fields_by_user_id_and_uuid(user_id=self.operation.user_id,
                                                                 uuid=self.operation.uuid, desired_fields=desired_fields)

        # If key is present, update the existing record.
        # original.check_schema_presence(schema_type="update")
        original_data = original.schema.model_dump(exclude={'uuid', 'uuid'}, exclude_none=True)

        # Keep a reference to the root of the original data and traverse through it
        current_data = original_data
        current_data = self.traverse_nested_structures(current_data=current_data)

        # Set the new value at the most nested level
        if isinstance(current_data, list):
            raise TypeError(
                f"Cannot set a value on a list at key '{self.operation.key[-1]}'. Expected a dictionary.")
        else:
            current_data[self.operation.key[-1]] = self.operation.value

        # Apply the adjusted cloned data back onto the record map
        original.schema.parent_key = original_data[self.operation.key[0]]

        # Update the database
        return db.update_from_record_map(original)

    def apply_list_insert_operation(self):
        """
        This function handles inserting a value into a list within a record.
        It handles different positions for the insert (prepend, append, before, after).
        It also handles cases where the list is nested within a combination of dictionaries and lists.
        """
        db = BaseComponentsDAL(session=dal.session(), model=self.operation.table)

        # Get the existing record.
        desired_fields = [self.operation.key[0]]
        original = db.get_desired_fields_by_user_id_and_uuid(user_id=self.operation.user_id,
                                                             uuid=self.operation.uuid, desired_fields=desired_fields)
        # original.check_schema_presence(schema_type="update")
        original_data = original.schema.model_dump(exclude={'uuid', 'uuid'}, exclude_none=True)

        # Keep a reference to the root of the original data
        current_data = original_data
        current_data = self.traverse_nested_structures(current_data=current_data)

        # list_field is a pointer to the list in the original_data object - doesn't hold the data itself
        list_field = current_data.setdefault(self.operation.key[-1], [])

        if not isinstance(list_field, list):
            raise ValueError(f"Field {self.operation.key[-1]} is not a list")

        # Insert the value at the correct position
        if self.operation.where == "prepend":
            list_field.insert(0, self.operation.value)
        elif self.operation.where == "append":
            list_field.append(self.operation.value)
        elif isinstance(self.operation.where, dict):
            if 'before' in self.operation.where:
                index = list_field.index(self.operation.where['before'])
                list_field.insert(index, self.operation.value)
            elif 'after' in self.operation.where:
                index = list_field.index(self.operation.where['after'])
                list_field.insert(index + 1, self.operation.value)

        # Update original record map with original
        original.schema.parent_key = original_data[self.operation.key[0]]

        # Update the record in the database
        return db.update_from_record_map(original)

    def apply_list_remove_operation(self) -> RecordMap:
        """
        This function handles removing a value from a list within a record.
        It also handles cases where the list is nested within a combination of dictionaries and lists.
        """
        db = BaseComponentsDAL(session=dal.session(), model=self.operation.table)

        # Get the existing record.
        desired_fields = [self.operation.key[0]]
        original = db.get_desired_fields_by_user_id_and_uuid(user_id=self.operation.user_id,
                                                             uuid=self.operation.uuid, desired_fields=desired_fields)
        # original.check_schema_presence(schema_type="update")
        original_data = original.schema.model_dump(exclude={'uuid', 'uuid'}, exclude_none=True)

        # Keep a reference to the root of the original data
        current_data = original_data
        current_data = self.traverse_nested_structures(current_data=current_data)

        # Access the list field
        list_field = current_data.get(self.operation.key[-1], [])

        if not isinstance(list_field, list):
            raise ValueError(f"Field {self.operation.key[-1]} is not a list")

        # Attempt to remove the value from the list
        try:
            list_field.remove(self.operation.value)
        except ValueError:
            raise ValueError(f"Value {self.operation.value} not found in the list")

        # Update original record map with original
        original.schema.parent_key = original_data[self.operation.key[0]]

        # Update the record in the database
        return db.update_from_record_map(original)
