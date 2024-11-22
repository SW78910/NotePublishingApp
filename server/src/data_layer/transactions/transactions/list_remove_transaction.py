"""This file contains the transaction for removing items from a list."""
from data_layer.transactions.operations import ListRemoveOperation
from data_layer.record_map.record_map import RecordMap
from data_layer.models.helper_functions.components.core_models.base_dal import BaseComponentsDAL
from data_layer.models.helper_functions.components.core_models.model_mapping import ModelType
from typing import Any, Union
from sqlalchemy.orm import Session


class ListRemoveTransaction:
    """
    This file removes items from a list.
    """

    def __init__(self, operation: ListRemoveOperation, session: Session):
        """
        The constructor for the class.
        """
        self.operation: ListRemoveOperation = operation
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

    def apply_list_remove_operation(self) -> bool:
        """
        Please see the full explanation of how the traversal works on the list_insert_transaction file. We traverse to
        the list we're trying to update on the model instance, and remove the desired item from the list.
        """
        db = BaseComponentsDAL(model=self.operation.table, session=self.session)
        desired_fields = ["user_id", "uuid", "version", self.operation.key[0]]
        conditions = [("user_id", self.operation.user_id), ("uuid", self.operation.uuid)]
        original = db.get_desired_fields_by_user_id_and_uuid(conditions=conditions, desired_fields=desired_fields)
        original_version_pre_change = original.schema.version
        original_data = original.schema.model_dump(exclude={'uuid', 'user_id'}, exclude_none=True)
        original.schema.version = original_version_pre_change + 1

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
        parent_key = self.operation.key[0]
        setattr(original.schema, parent_key, original_data[parent_key])

        # Update the record in the database
        return db.update_from_record_map(record_map=original, version_pre_change=original_version_pre_change,
                                         return_get=False)
