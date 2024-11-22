"""This file allows us to recursively undelete and reverse previous soft deletes."""
from data_layer.transactions.operations import UndeleteRecursiveOperation
from data_layer.record_map.record_map import RecordMap
from data_layer.models.helper_functions.components.recursive_operations.recursive_operations import RecursiveOperations
from data_layer.record_map.record_map_tree import RecordMapTree
from sqlalchemy.orm import Session


class UndeleteRecursiveTransaction:
    """
    This class allows us to recursively undelete and reverse previous soft deletes.
    """

    def __init__(self, operation: UndeleteRecursiveOperation, session: Session):
        """
        The constructor method for the class.
        """
        self.operation: UndeleteRecursiveOperation = operation
        self.session: Session = session

    @staticmethod
    def checks_pre_undelete(record_map: RecordMap) -> bool:
        """
        These are the checks we perform before undeleting a component. First we check that the item is actually deleted.

        Then we check to see if the item actually has delete_by_parent as False but is deleted. If this was the case,
        this would mean that as we're recursively traversing the tree, we reached an item which is the parent of
        a separate deletion operation. So we return true and skip it.

        The last check is used for the root node. The root
        node should have deleted_by_parent as False as it should be the parent of a soft deleted tree.
        """
        if record_map.schema.deleted is False:
            raise ValueError(f"Error while undeleting record map tree - Record Map with uuid - {record_map.schema.uuid} in tree isn't deleted.")
        if record_map.schema.deleted is True and record_map.schema.deleted_by_parent is False:
            return True
        if record_map.schema.deleted is True and record_map.schema.deleted_by_parent is True:
            return False

    def recursively_undelete(self, record_map_tree: RecordMapTree, recursive_dal: RecursiveOperations) -> None:
        """
        This method allows us to recursively undelete. We take in a record map tree, do the necessary checks, set the
        necessary fields to be undeleted, then update the database.
        """
        for child in record_map_tree.children:
            if self.checks_pre_undelete(record_map=child.record_map) is True:
                continue

            child_version_pre_change = child.record_map.schema.version
            child.record_map.schema.version = child_version_pre_change + 1
            child.record_map.schema.deleted = False
            child.record_map.schema.deleted_by_parent = False

            recursive_dal.model = child.record_map.model
            if recursive_dal.update_from_record_map(record_map=child.record_map, version_pre_change=child_version_pre_change,
                                                    return_get=False, set_to_none=["deleted_at"]):
                self.recursively_undelete(record_map_tree=child, recursive_dal=recursive_dal)

    def apply_undelete_recursive_operation(self) -> bool:
        """
        This is our root operation in which we initiate the recursive un-deletion. We get the root node, set the
        necessary fields, and begin the recursion.
        """
        recursive_operations = RecursiveOperations(model=self.operation.start_table,
                                                   operation_type=self.operation.type.value,
                                                   user_id=self.operation.user_id,
                                                   check_deleted=True,
                                                   session=self.session)
        rmt = recursive_operations.recursively_build_tree(uuid=self.operation.uuid)

        if self.checks_pre_undelete(record_map=rmt.record_map) is False:
            raise ValueError("Root node to undelete must have deleted by parent as False.")

        root_version_pre_change = rmt.record_map.schema.version
        rmt.record_map.schema.version = root_version_pre_change + 1
        rmt.record_map.schema.deleted = False
        rmt.record_map.schema.deleted_by_parent = False

        recursive_operations.model = rmt.record_map.model
        recursive_operations.update_from_record_map(record_map=rmt.record_map, version_pre_change= root_version_pre_change,
                                                    return_get=False, set_to_none=["deleted_at"])

        self.recursively_undelete(record_map_tree=rmt, recursive_dal=recursive_operations)

        return True
