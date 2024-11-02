from data_layer.transactions.operations import DeleteRecursiveOperation
from data_layer.record_map.record_map import RecordMap
from data_layer.models.helper_functions.components.core_models.base_dal import BaseComponentsDAL
from data_layer.models.helper_functions.components.recursive_operations.recursive_operations import RecursiveOperations
from typing import Any, Union, Dict
from data_layer.record_map.record_map_tree import RecordMapTree
from sqlalchemy.orm import Session


class DeleteRecursiveTransaction:

    def __init__(self, operation: DeleteRecursiveOperation, session: Session):
        self.operation: DeleteRecursiveOperation = operation
        self.session: Session = session

    @staticmethod
    def checks_pre_deletion(record_map: RecordMap) -> bool:
        if record_map.schema.deleted is True and record_map.schema.deleted_by_parent is True:
            raise ValueError(f"Record Map with uuid - {record_map.schema.uuid} in tree is already deleted and not in a separate operation.")
        if record_map.schema.deleted is True and record_map.schema.deleted_by_parent is False:
            return True
        return False

    def recursively_soft_delete(self, record_map_tree: RecordMapTree, recursive_dal: RecursiveOperations) -> None:
        for child in record_map_tree.children:
            if self.checks_pre_deletion(record_map=child.record_map) is True:
                continue

            child.record_map.schema.deleted = True
            child.record_map.schema.deleted_at = self.operation.deletion_time
            child.record_map.schema.deleted_by_parent = True

            recursive_dal.model = child.record_map.model
            if recursive_dal.update_from_record_map(record_map=child.record_map, return_get=False):
                self.recursively_soft_delete(record_map_tree=child, recursive_dal=recursive_dal)

    def apply_delete_recursive_operation(self) -> bool:
        recursive_operations = RecursiveOperations(model=self.operation.start_table,
                                                   operation_type=self.operation.type.value,
                                                   user_id=self.operation.user_id,
                                                   check_deleted=True,
                                                   session=self.session)
        rmt = recursive_operations.recursively_build_tree(uuid=self.operation.uuid)

        self.checks_pre_deletion(record_map=rmt.record_map)
        rmt.record_map.schema.deleted = True
        rmt.record_map.schema.deleted_at = self.operation.deletion_time

        recursive_operations.model = rmt.record_map.model
        recursive_operations.update_from_record_map(record_map=rmt.record_map, return_get=False)

        self.recursively_soft_delete(record_map_tree=rmt, recursive_dal=recursive_operations)

        return True
