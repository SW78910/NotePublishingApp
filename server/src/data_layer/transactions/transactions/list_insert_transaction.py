from data_layer.transactions.operations import ListInsertOperation
from data_layer.record_map.record_map import RecordMap
from data_layer.models.helper_functions.components.core_models.base_dal import BaseComponentsDAL
from data_layer.models.helper_functions.components.core_models.model_mapping import ModelType
from typing import Any, Union
from sqlalchemy.orm import Session


class ListInsertTransaction:

    def __init__(self, operation: ListInsertOperation, session: Session):
        self.operation: ListInsertOperation = operation
        self.session: Session = session

    def traverse_nested_structures(self, current_data: dict[Any, Any]) -> Union[dict, list]:
        """
        Navigate through the nested structure, handling both dicts and lists
        """
        for key in self.operation.key[:-1]:
            if key not in current_data:
                raise KeyError(f"Expected key {key} not found in the nested structure current_data when "
                               f"doing operation {self.operation.type.value} on the {self.operation.table} table.")
            current_data = current_data[key]
        return current_data

    def apply_list_insert_operation(self) -> RecordMap:
        """
        This function handles inserting a value into a list within a record.
        It handles different positions for the insert (prepend, append, before, after).
        It also handles cases where the list is nested within a combination of dictionaries and lists.
        """
        db = BaseComponentsDAL(model=self.operation.table, session=self.session)
        desired_fields = ["user_id", "uuid", self.operation.key[0]]
        conditions = [("user_id", self.operation.user_id), ("uuid", self.operation.uuid)]
        original = db.get_desired_fields_by_user_id_and_uuid(conditions=conditions, desired_fields=desired_fields)
        original_data = original.schema.model_dump(exclude={'uuid', 'user_id'}, exclude_none=True, mode="json")

        # Keep a reference to the root of the original data
        current_data = original_data
        current_data = self.traverse_nested_structures(current_data=current_data)

        # list_field is a pointer to the list in the original_data object - doesn't hold the data itself
        list_field = current_data[self.operation.key[-1]]

        if not isinstance(current_data[self.operation.key[-1]], list):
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
        parent_key = self.operation.key[0]
        setattr(original.schema, parent_key, original_data[parent_key])

        # Update the record in the database
        return db.update_from_record_map(record_map=original)
