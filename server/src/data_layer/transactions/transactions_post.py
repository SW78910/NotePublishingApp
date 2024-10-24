from data_layer.transactions.operations import ComponentPostOperations, SetOperation, ListInsertOperation, \
    ListRemoveOperation, SetDeletedRecursiveOperation, HardDeleteOperation, CreateOperation
from data_layer.record_map.record_map import RecordMap
from data_layer.models.helper_functions.components.core_models.base_dal import BaseComponentsDAL
from data_layer.models.helper_functions.components.recursive_operations.recursive_operations import RecursiveOperations
from typing import Any, Union, Dict
from data_layer.record_map.record_map_tree import RecordMapTree
from data_layer.models.helper_functions.components.core_models.model_mapping import ModelType


class TransactionsPost:
    """
    A limitation of this class is it assumes that any list will be the end point within
    the nested structure you're accessing.
    """

    def __init__(self, operation: ComponentPostOperations):
        self.operation = operation

    def apply_operation(self) -> Union[RecordMap, bool, Dict]:
        if isinstance(self.operation, SetOperation):
            return self.apply_set_operation(operation=self.operation)
        elif isinstance(self.operation, ListInsertOperation):
            return self.apply_list_insert_operation(operation=self.operation)
        elif isinstance(self.operation, ListRemoveOperation):
            return self.apply_list_remove_operation(operation=self.operation)
        elif isinstance(self.operation, CreateOperation):
            return self.apply_create_operation(operation=self.operation)
        elif isinstance(self.operation, SetDeletedRecursiveOperation):
            return self.apply_set_deleted_operation(operation=self.operation)
        # elif isinstance(self.operation, HardDeleteOperation):
        #     return self.apply_hard_delete_operation(operation=self.operation)
        else:
            raise ValueError(f"Unknown operation: {self.operation}")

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

    def recursively_soft_delete(self, record_map_tree: RecordMapTree, recursive_dal: RecursiveOperations,
                                set_deleted: bool) -> None:
        for child in record_map_tree.children:
            child.record_map.schema.deleted = set_deleted
            if recursive_dal.update_from_record_map(record_map=child.record_map, commit=False, return_get=False):
                self.recursively_soft_delete(record_map_tree=child, recursive_dal=recursive_dal, set_deleted=set_deleted)

    # def recursively_hard_delete(self, record_map_tree: RecordMapTree, recursive_dal: RecursiveOperations) -> None:
    #     for child in record_map_tree.children:
    #         if recursive_dal.delete(uuid=child.record_map.schema.uuid, user_id=child.record_map.schema.user_id, commit=False):
    #             self.recursively_hard_delete(record_map_tree=child, recursive_dal=recursive_dal)

    def apply_set_operation(self, operation: SetOperation) -> RecordMap:
        """
        This function does 1 of 2 things. If they key field of the operation is empty,
        it creates a new record in the db. If the key field is present, it updates 1 field
        in the db (the field belonging to the key name).
        """
        desired_fields = ["user_id", "uuid", operation.key[0]]
        db = BaseComponentsDAL(model=operation.table)
        conditions = [("user_id", operation.user_id), ("uuid", operation.uuid)]
        original = db.get_desired_fields_by_user_id_and_uuid(conditions=conditions, desired_fields=desired_fields)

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
        parent_key = operation.key[0]
        setattr(original.schema, parent_key, original_data[parent_key])

        # Update the database
        return db.update_from_record_map(original)

    def apply_list_insert_operation(self, operation: ListInsertOperation):
        """
        This function handles inserting a value into a list within a record.
        It handles different positions for the insert (prepend, append, before, after).
        It also handles cases where the list is nested within a combination of dictionaries and lists.
        """
        db = BaseComponentsDAL(model=operation.table)
        desired_fields = ["user_id", "uuid", operation.key[0]]
        conditions = [("user_id", operation.user_id), ("uuid", operation.uuid)]
        original = db.get_desired_fields_by_user_id_and_uuid(conditions=conditions, desired_fields=desired_fields)
        original_data = original.schema.model_dump(exclude={'uuid', 'uuid'}, exclude_none=True)

        # Keep a reference to the root of the original data
        current_data = original_data
        current_data = self.traverse_nested_structures(current_data=current_data)

        # list_field is a pointer to the list in the original_data object - doesn't hold the data itself
        list_field = current_data[operation.key[-1]]

        if not isinstance(current_data[operation.key[-1]], list):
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
        parent_key = operation.key[0]
        setattr(original.schema, parent_key, original_data[parent_key])

        # Update the record in the database
        return db.update_from_record_map(original)

    def apply_list_remove_operation(self, operation: ListRemoveOperation) -> RecordMap:
        """
        This function handles removing a value from a list within a record.
        It also handles cases where the list is nested within a combination of dictionaries and lists.
        """
        db = BaseComponentsDAL(model=operation.table)
        desired_fields = ["user_id", "uuid", operation.key[0]]
        conditions = [("user_id", operation.user_id), ("uuid", operation.uuid)]
        original = db.get_desired_fields_by_user_id_and_uuid(conditions=conditions, desired_fields=desired_fields)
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
        parent_key = operation.key[0]
        setattr(original.schema, parent_key, original_data[parent_key])

        # Update the record in the database
        return db.update_from_record_map(original)

    def apply_create_operation(self, operation: CreateOperation) -> RecordMap:
        parent_table = ModelType.instantiate_enum(table_type=operation.parent.table)
        child_table = operation.child.table
        if parent_table.get_child_model().to_str() != child_table:
            raise ValueError(f"Child and parent aren't in correct hierarchy - Can't add uuid of {child_table} instance "
                             f"to children field on {parent_table.to_str()}")

        db = BaseComponentsDAL(model=operation.child.table)

        child_record_map = RecordMap(model=db.model.value)
        child_record_map.populate(data=operation.child.child.model_dump(), operation_type="create")
        new_child_record_map = db.create(record_map=child_record_map, commit=False)

        self.apply_list_insert_operation(operation=operation.parent)

        return new_child_record_map

    def apply_set_deleted_operation(self, operation: SetDeletedRecursiveOperation) -> Dict:
        set_deleted = operation.value
        conditions = []
        if set_deleted is True:
            conditions = [("deleted", False)]
        elif set_deleted is False:
            conditions = [("deleted", True)]

        recursive_operations = RecursiveOperations(model=operation.start_point,
                                                   operation_type=operation.type.value,
                                                   user_id=operation.user_id,
                                                   conditions=conditions)
        rmt = recursive_operations.recursively_build_tree(uuid=operation.uuid)
        rmt.record_map.schema.deleted = set_deleted
        recursive_operations.update_from_record_map(record_map=rmt.record_map, commit=False, return_get=False)

        self.recursively_soft_delete(record_map_tree=rmt, recursive_dal=recursive_operations, set_deleted=set_deleted)
        recursive_operations.commit_or_rollback()

        return rmt.traverse_to_dict_and_update_deleted(deleted_update=set_deleted)

    # def apply_hard_delete_operation(self, operation: HardDeleteOperation) -> bool:
    #     for target in operation.deletion_targets:
    #         recursive_operations = RecursiveOperations(model=operation.start_point,
    #                                                    operation_type=operation.type.value,
    #                                                    user_id=target[1])
    #         rmt = recursive_operations.recursively_build_tree(uuid=target[0])
    #         recursive_operations.delete(uuid=rmt.record_map.schema.uuid, user_id=rmt.record_map.schema.user_id, commit=False)
    #
    #         self.recursively_hard_delete(record_map_tree=rmt, recursive_dal=recursive_operations)
    #         recursive_operations.commit_or_rollback()
    #
    #     return True




