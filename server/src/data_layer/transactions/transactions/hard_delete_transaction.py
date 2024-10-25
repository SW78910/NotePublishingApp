# def recursively_hard_delete(self, record_map_tree: RecordMapTree, recursive_dal: RecursiveOperations) -> None:
#     for child in record_map_tree.children:
#         if recursive_dal.delete(uuid=child.record_map.schema.uuid, user_id=child.record_map.schema.user_id, commit=False):
#             self.recursively_hard_delete(record_map_tree=child, recursive_dal=recursive_dal)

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