"""This file contains the class representing the set transaction."""
from data_layer.transactions.operations import SetOperation
from data_layer.record_map.record_map import RecordMap
from data_layer.models.helper_functions.components.core_models.base_dal import BaseComponentsDAL
from sqlalchemy.orm import Session
from typing import Any, Union


class SetTransaction:
    """
    This class represents the set transaction.
    """

    def __init__(self, operation: SetOperation, session: Session):
        """
        The constructor for the class.
        """
        self.operation: SetOperation = operation
        self.session: Session = session

    def traverse_nested_structures(self, current_data: dict[Any, Any]) -> Union[dict, list]:
        """
        Please see the full explanation of how the traversal works on the list_insert_transaction file. This traverses
        current_data, which is a reference to original_data, which represents the field we're updating.
        """
        for key in self.operation.key[:-1]:
            if key not in current_data:
                raise KeyError(f"Expected key {key} not found in the nested structure current_data when "
                               f"doing operation {self.operation.type.value} on the {self.operation.table} table.")
            current_data = current_data[key]
        return current_data

    def apply_set_operation(self) -> bool:
        """
        Please see the full explanation of how the traversal works on the list_insert_transaction file. We traverse to
        the field we're trying to update on the model instance, and set the new value over the old one. Crucially,
        this transaction is to set values on a type other than list, and will throw an error if we try and set an item
        on a list.
        """
        desired_fields = ["user_id", "uuid", "version", self.operation.key[0]]
        db = BaseComponentsDAL(model=self.operation.table, session=self.session)
        conditions = [("user_id", self.operation.user_id), ("uuid", self.operation.uuid)]
        original = db.get_desired_fields_by_user_id_and_uuid(conditions=conditions, desired_fields=desired_fields)
        original_version_pre_change = original.schema.version

        # If key is present, update the existing record.
        original_data = original.schema.model_dump(exclude={'uuid', 'user_id'}, exclude_none=True)
        original.schema.version = original_version_pre_change + 1

        # Keep a reference to the root of the original data and traverse through it
        current_data = original_data
        current_data = self.traverse_nested_structures(current_data=current_data)

        # Set the new value at the most nested level
        if isinstance(current_data[self.operation.key[-1]], list):
            raise TypeError(
                f"Cannot set a value on a list at key '{self.operation.key[-1]}'.")
        else:
            current_data[self.operation.key[-1]] = self.operation.value

        # Apply the adjusted cloned data back onto the record map
        parent_key = self.operation.key[0]
        setattr(original.schema, parent_key, original_data[parent_key])

        # Update the database
        return db.update_from_record_map(record_map=original, version_pre_change=original_version_pre_change,
                                         return_get=True)
