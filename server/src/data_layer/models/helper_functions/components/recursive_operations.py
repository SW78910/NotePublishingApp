from typing import List, Optional, Union
from data_layer.record_map.record_map_tree import RecordMapTree
from data_layer.models.helper_functions.components.model_mapping import ModelType
from data_layer.models.helper_functions.components.utils import RecursiveOperationType
from data_layer.models.helper_functions.components.base_dal import BaseComponentsDAL


class RecursiveOperations(BaseComponentsDAL):
    def __init__(self, model: str, operation_type: str, user_id: int,
                 break_point: Optional[ModelType] = None):
        super().__init__(model=model)
        self.operation_type: RecursiveOperationType = RecursiveOperationType.instantiate_enum(operation_type=operation_type)
        self.break_point: Optional[ModelType] = break_point
        self.user_id: int = user_id

        if self.operation_type == RecursiveOperationType.GetRecursive:
            self.check_deleted: bool = False
            self.desired_fields: Optional[List[str]] = None
        else:
            self.check_deleted: bool = True
            self.desired_fields: Optional[List[str]] = ["uuid", "user_id", "children", "deleted"]

    def get_root_node(self, uuid: str) -> RecordMapTree:
        if self.operation_type == RecursiveOperationType.SetRecursive or self.operation_type == RecursiveOperationType.HardDelete:
            root_record_map = self.get_desired_fields_by_user_id_and_uuid(uuid=uuid, user_id=self.user_id,
                                                                          check_deleted=self.check_deleted,
                                                                          desired_fields=self.desired_fields)
        else:
            root_record_map = self.get_by_user_id_and_uuid(uuid=uuid, user_id=self.user_id, check_deleted=self.check_deleted)

        rmt_children = self.get_children(user_id=self.user_id, parent_uuids=root_record_map.schema.children,
                                         check_deleted=self.check_deleted, desired_fields=self.desired_fields)

        root_record_map_tree = RecordMapTree(record_map=root_record_map)
        root_record_map_tree.populate_children(child_record_maps=rmt_children)

        return root_record_map_tree

    def recursive_function(self, record_map_trees: List[RecordMapTree]) -> Union[List[RecordMapTree], List]:
        child_record_map_trees = []

        for tree in record_map_trees:
            for child in tree.children:
                rmt_children = self.get_children(user_id=self.user_id, parent_uuids=child.schema.children,
                                                 check_deleted=self.check_deleted, desired_fields=self.desired_fields)
                child.populate_children(child_record_maps=rmt_children)
                child_record_map_trees.append(child)

        return child_record_map_trees

    def recursively_build_tree(self, uuid: str) -> RecordMapTree:
        """
        The break point is the model type in the hierarchy at which we don't get something. If the break point is
        cards, and we start at site, we retrieve all pages for the given site. But don't get any cards.
        """
        root_record_map_tree = self.get_root_node(uuid=uuid)
        record_map_trees = [root_record_map_tree]

        while len(record_map_trees) > 0:
            self.model = self.model.get_child_model()

            if self.break_point and self.model == self.break_point.value:
                break
            record_map_trees = self.recursive_function(record_map_trees=record_map_trees)
        return root_record_map_tree
