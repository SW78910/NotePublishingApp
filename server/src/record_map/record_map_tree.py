from record_map.record_map import RecordMap
from typing import TypeVar, List, Tuple, Any, Dict, Optional
from database import dal
from models.helper_functions.base_dal import BaseDAL
from models.model_definition.model_mapping import ModelType


T = TypeVar('T', bound=dal.BASE)


class RecordMapTree:
    def __init__(self, record_map: RecordMap[T]):
        self.record_map: RecordMap = record_map
        self.children: [RecordMapTree] = []

    def add_child(self, child: 'RecordMapTree'):
        """ Add a child RecordMapTree node. """
        self.children.append(child)

    def populate_children(self, base_dal: BaseDAL, conditions: List[Tuple[str, Any]],
                          desired_fields: Optional[List[str]] = None) -> 'RecordMapTree':

        for child in self.record_map.data['children']:
            child_record_map = base_dal.get_by_uuid(uuid=child, conditions=conditions, desired_fields=desired_fields)
            child_record_map_tree = RecordMapTree(record_map=child_record_map)
            self.add_child(child_record_map_tree)

        return self

    def populate_children_via_relations(self, base_dal: BaseDAL, conditions: List[Tuple[str, Any]], parent_model: ModelType,
                                        parent_uuid: str, desired_fields: Optional[List[str]] = None) -> 'RecordMapTree':
        child_record_maps = base_dal.get_related(
            related_model=parent_model,
            related_field="uuid",
            related_value=parent_uuid,
            conditions=conditions,
            desired_fields=desired_fields
        )

        for child_record_map in child_record_maps:
            child_record_map_tree = RecordMapTree(record_map=child_record_map)
            self.add_child(child_record_map_tree)

        return self

    def traverse_to_dict(self) -> Dict:
        """
        Traverse the RecordMapTree starting from the root node and return a nested dictionary
        with the structure where each node type (e.g., site, page, card) is nested under the
        correct key (e.g., pages, cards, blocks).
        """
        node_type = self.record_map.model.to_str_plural()
        node_dict = {node_type: [dict(self.record_map.data)]}

        children_key = self.record_map.model.get_child_model().to_str_plural()

        if self.children:
            node_dict[node_type][0][children_key] = [child.traverse_to_dict() for child in self.children]

        return node_dict
