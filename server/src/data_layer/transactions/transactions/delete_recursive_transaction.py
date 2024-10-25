from data_layer.transactions.operations import DeleteRecursiveOperation
from data_layer.record_map.record_map import RecordMap
from data_layer.models.helper_functions.components.core_models.base_dal import BaseComponentsDAL
from data_layer.models.helper_functions.components.recursive_operations.recursive_operations import RecursiveOperations
from typing import Any, Union, Dict
from data_layer.record_map.record_map_tree import RecordMapTree
from data_layer.models.helper_functions.components.core_models.model_mapping import ModelType


class DeleteRecursiveTransaction:

    def __int__(self, operation: DeleteRecursiveOperation, commit: bool):
        self.operation: DeleteRecursiveOperation = operation
        self.commit: bool = commit

    def recursively_soft_delete(self, record_map_tree: RecordMapTree, recursive_dal: RecursiveOperations,
                                set_deleted: bool) -> None:
        for child in record_map_tree.children:
            child.record_map.schema.deleted = set_deleted
            if recursive_dal.update_from_record_map(record_map=child.record_map, commit=False, return_get=False):
                self.recursively_soft_delete(record_map_tree=child, recursive_dal=recursive_dal, set_deleted=set_deleted)

    def apply_delete_recursive_operation(self) -> Dict:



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