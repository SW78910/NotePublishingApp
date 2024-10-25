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






