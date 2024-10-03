from data_layer.record_map.record_map import RecordMap
from typing import TypeVar, List, Tuple, Any, Dict, Optional
from data_layer.models.helper_functions.components.core_models.model_mapping import ModelType


class RecordMapTree:
    def __init__(self, record_map: RecordMap):
        self.record_map: RecordMap = record_map
        self.children: [RecordMapTree] = []

    def add_child(self, child: 'RecordMapTree'):
        """ Add a child RecordMapTree node. """
        self.children.append(child)

    def populate_children(self, child_record_maps: List[RecordMap]) -> 'RecordMapTree':
        for child in child_record_maps:
            child_record_map_tree = RecordMapTree(record_map=child)
            self.add_child(child_record_map_tree)

        return self

    def traverse_to_dict(self) -> Dict:
        """
        Traverse the RecordMapTree starting from the root node and return a nested dictionary
        with the structure where each node type (e.g., site, page, card) is nested under the
        correct key (e.g., pages, cards, blocks).
        """
        self.record_map.check_schema_presence(schema_type="get")

        node_type = self.record_map.model.to_str_plural()
        node_dict = {node_type: [self.record_map.schema.model_dump()]}

        children_key = self.record_map.model.get_child_model().to_str_plural()

        if self.children:
            node_dict[node_type][0][children_key] = [child.traverse_to_dict() for child in self.children]

        return node_dict

    def traverse_to_dict_and_update_deleted(self, deleted_update: bool) -> Dict:
        """
        Traverse the RecordMapTree starting from the root node and return a nested dictionary
        with the structure where each node type (e.g., site, page, card) is nested under the
        correct key (e.g., pages, cards, blocks). But it also updates the value of
        """
        self.record_map.check_schema_presence(schema_type="get")
        record_map_as_dict = self.record_map.schema.model_dump()

        if self.record_map.model != ModelType.SITE:
            record_map_as_dict["deleted"] = deleted_update

        node_type = self.record_map.model.to_str_plural()
        node_dict = {node_type: [record_map_as_dict]}

        children_key = self.record_map.model.get_child_model().to_str_plural()

        if self.children:
            node_dict[node_type][0][children_key] = [child.traverse_to_dict_and_update_deleted(deleted_update=deleted_update) for child in self.children]

        return node_dict

