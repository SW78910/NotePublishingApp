"""Recursively soft deletes."""
from data_layer.transactions.operations import DeleteRecursiveOperation
from data_layer.record_map.record_map import RecordMap
from data_layer.models.helper_functions.components.recursive_operations.recursive_operations import RecursiveOperations
from data_layer.record_map.record_map_tree import RecordMapTree
from sqlalchemy.orm import Session


class DeleteRecursiveTransaction:
    """
    This transaction recursively soft deletes down a hierarchy. Meaning if you soft deleted a page, all cards and
    blocks within that page would also be soft deleted.
    """

    def __init__(self, operation: DeleteRecursiveOperation, session: Session):
        """
        Constructor for the class.
        """
        self.operation: DeleteRecursiveOperation = operation
        self.session: Session = session

    @staticmethod
    def checks_pre_deletion(record_map: RecordMap) -> bool:
        """
        Performs these checks pre-deleting something. We check that it isn't already deleted and deleted by parent.
        This would mean it's not a separate deletion operation because deleted by parent is True (meaning it wasn't the
        parent of another deletion operation). This basically shouldn't happen. It means we've somehow skipped a parent
        and are traversing deleted items of another deletion operation.

        We also check to see if deleted by parent is False - this would mean that we've reached the parent of another
        deletion operation. If this is the case, we skip the recursive loop as seen in the recursively_soft_delete
        method.
        """
        if record_map.schema.deleted is True and record_map.schema.deleted_by_parent is True:
            raise ValueError(f"Record Map with uuid - {record_map.schema.uuid} in tree is already deleted and not in a separate operation.")
        if record_map.schema.deleted is True and record_map.schema.deleted_by_parent is False:
            return True
        return False

    def recursively_soft_delete(self, record_map_tree: RecordMapTree, recursive_dal: RecursiveOperations) -> None:
        """
        This is our recursive method that loops through the children on a record map tree node. We perform the deletion
        checks. We then set all fields to be deleted, then update the database with the new values.
        """
        for child in record_map_tree.children:
            if self.checks_pre_deletion(record_map=child.record_map) is True:
                continue

            child_record_version_pre_change = child.record_map.schema.version
            child.record_map.schema.version = child_record_version_pre_change + 1
            child.record_map.schema.deleted = True
            child.record_map.schema.deleted_at = self.operation.deletion_time
            child.record_map.schema.deleted_by_parent = True

            recursive_dal.model = child.record_map.model
            if recursive_dal.update_from_record_map(record_map=child.record_map, return_get=False,
                                                    version_pre_change=child_record_version_pre_change):
                self.recursively_soft_delete(record_map_tree=child, recursive_dal=recursive_dal)

    def apply_delete_recursive_operation(self) -> bool:
        """
        This is how we apply the recursive delete operation. We first build a RMT holding all the items to recursively
        delete. We then set the root node to be deleted, and feed it into our recursive function. We return a bool
        if everything works.
        """
        recursive_operations = RecursiveOperations(model=self.operation.start_table,
                                                   operation_type=self.operation.type.value,
                                                   user_id=self.operation.user_id,
                                                   check_deleted=True,
                                                   session=self.session)
        rmt = recursive_operations.recursively_build_tree(uuid=self.operation.uuid)

        self.checks_pre_deletion(record_map=rmt.record_map)
        root_record_version_pre_change = rmt.record_map.schema.version
        rmt.record_map.schema.version = root_record_version_pre_change + 1
        rmt.record_map.schema.deleted = True
        rmt.record_map.schema.deleted_at = self.operation.deletion_time

        recursive_operations.model = rmt.record_map.model
        recursive_operations.update_from_record_map(record_map=rmt.record_map, return_get=False,
                                                    version_pre_change=root_record_version_pre_change)

        self.recursively_soft_delete(record_map_tree=rmt, recursive_dal=recursive_operations)

        return True
