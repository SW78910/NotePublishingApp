"""This file is responsible for inserting an item into a list."""
from data_layer.transactions.operations import ListInsertOperation
from data_layer.record_map.record_map import RecordMap
from data_layer.models.helper_functions.components.core_models.base_dal import BaseComponentsDAL
from data_layer.models.helper_functions.components.core_models.model_mapping import ModelType
from typing import Any, Union
from sqlalchemy.orm import Session


class ListInsertTransaction:
    """
    This transaction is used for list inserts.
    """

    def __init__(self, operation: ListInsertOperation, session: Session):
        """
        This is the constructor for the class.
        """
        self.operation: ListInsertOperation = operation
        self.session: Session = session

    def traverse_nested_structures(self, current_data: dict[Any, Any]) -> Union[dict, list]:
        """Traverses a nested dictionary structure to reach a target sub-level.

        This method navigates through the `current_data` dictionary, which represents the
        model field being edited. The traversal follows a series of keys specified in `self.operation.key`,
        iterating through all keys except the last. Each key in the sequence is used to access
        a deeper level within `current_data`, with each assignment storing a reference to the
        nested structure at the current level.

        Python’s dictionary assignment allows this traversal to store a reference to each nested
        dictionary level instead of creating copies. Thus, `current_data = current_data[key]`
        does not produce a new dictionary; it merely reassigns `current_data` to point to the
        deeper level in the structure. This behavior ensures that modifications at each step
        of the traversal directly affect the nested data within the original `current_data`
        dictionary.

        If a key in the sequence is not found, a `KeyError` is raised, providing information
        on the expected key and the context (operation type and table) in which the traversal
        failed."""
        for key in self.operation.key[:-1]:
            if key not in current_data:
                raise KeyError(f"Expected key {key} not found in the nested structure current_data when "
                               f"doing operation {self.operation.type.value} on the {self.operation.table} table.")
            current_data = current_data[key]
        return current_data

    def apply_list_insert_operation(self) -> bool:
        """
        Inserts a value into a list within a nested dictionary structure. The 'where' attribute in
        'self.operation' determines the insertion position.

        First, the function retrieves the original data from the database, obtaining the specific
        fields needed for the operation. The `traverse_nested_structures` method is then used
        to reach the sub level containing the target list within a potentially complex, nested
        structure of dictionaries and lists. This traversal leverages Python’s dictionary
        assignment, where each assignment `current_data = current_data[key]` updates `current_data`
        to reference the nested dictionary level at `key`, thus modifying the original structure
        directly without creating intermediate copies.

        After reaching the target level, `list_field` is assigned a reference to the specific list
        within `current_data`. Because `list_field` points to the original list in the data
        structure, any modifications (e.g., `list_field.insert()`) directly affect the original
        data. The `where` parameter in `self.operation` specifies the exact position for the
        insertion, and this position is handled accordingly (e.g., "prepend", "append", "before",
        "after").

        Once the modification is complete, the original dictionary structure is updated in the
        database by setting the modified list back to its position within `original.schema`.
        The updated `RecordMap` is then saved to persist the change.

        When you do current_data = original_data, current_data doesn’t hold a copy of original_data;
        it simply points to the same dictionary in memory. This means any changes made through
        current_data will directly affect original_data.
        """
        db = BaseComponentsDAL(model=self.operation.table, session=self.session)
        desired_fields = ["user_id", "uuid", "version", self.operation.key[0]]
        conditions = [("user_id", self.operation.user_id), ("uuid", self.operation.uuid)]
        original = db.get_desired_fields_by_user_id_and_uuid(conditions=conditions, desired_fields=desired_fields)
        original_version_pre_change = original.schema.version
        original_data = original.schema.model_dump(exclude={'uuid', 'user_id'}, exclude_none=True, mode="json")
        original.schema.version = original_version_pre_change + 1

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
        return db.update_from_record_map(record_map=original, version_pre_change=original_version_pre_change,
                                         return_get=False)
