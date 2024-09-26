from typing import List, Any, Optional, Tuple, Dict, Union
from data_layer.record_map.record_map_tree import RecordMapTree
from data_layer.models.helper_functions.components.model_mapping import ModelType
from data_layer.models.helper_functions.components.mixins.utils import set_core_conditions


class RecursiveMixin:
    def get_record_maps_for_rmt(self, user_id: int, record_map_tree: RecordMapTree, conditions: List[Tuple[str, Any]]) -> RecordMapTree:
        for child in record_map_tree.record_map.schema.children:
            try:
                child_record_map = self.get_by_user_id_and_uuid(uuid=child, user_id=user_id, conditions=conditions)
                # child_record_map.check_schema_presence(schema_type="get")
                record_map_tree.add_child(child_record_map)
            except ValueError as e:
                raise ValueError(f"Error fetching child (uuid: {child}) of RMT: {record_map_tree} in recursive tree "
                                 f"build on model: {self.model}: {e}")
        return record_map_tree

    def get_root_node(self, uuid: str, user_id: int, conditions: List[Tuple[str, Any]]) -> RecordMapTree:
        root_record_map = self.get_by_user_id_and_uuid(uuid=uuid, user_id=user_id, conditions=conditions)
        # root_record_map.check_schema_presence(schema_type="get")

        root_record_map_tree = RecordMapTree(record_map=root_record_map)
        root_record_map_tree = self.get_record_maps_for_rmt(user_id=user_id, record_map_tree=root_record_map_tree,
                                                            conditions=conditions)
        return root_record_map_tree

    def recursive_function(self, user_id: int, record_map_trees: List[RecordMapTree], conditions: List[Tuple[str, Any]]) \
            -> Union[List[RecordMapTree], List]:
        child_record_map_trees = []

        for tree in record_map_trees:
            for child in tree.children:
                child = self.get_record_maps_for_rmt(user_id=user_id, record_map_tree=child, conditions=conditions)
                child_record_map_trees.append(child)

        return child_record_map_trees

    def recursively_build_tree(self, uuid: str, user_id: int, conditions: Optional[List[Tuple[str, Any]]] = None,
                               break_point: Optional[ModelType] = None, check_deleted: bool = False) -> RecordMapTree:
        """
        The break point is the model type in the hierarchy at which we don't get something. If the break point is
        cards, and we start at site, we retrieve all pages for the given site. But don't get any cards.
        """
        conditions = set_core_conditions(uuid=uuid, user_id=user_id, conditions=conditions, check_deleted=check_deleted)

        root_record_map_tree = self.get_root_node(uuid=uuid, user_id=user_id, conditions=conditions)
        record_map_trees = [root_record_map_tree]

        while len(record_map_trees) > 0:
            self.model = self.model.get_child_model()

            if break_point and self.model == break_point.value:
                break
            record_map_trees = self.recursive_function(user_id=user_id, record_map_trees=record_map_trees,
                                                       conditions=conditions)
        return root_record_map_tree
