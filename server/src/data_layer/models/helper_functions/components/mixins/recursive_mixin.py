from typing import List, Any, Optional, Tuple, Dict, Union
from data_layer.record_map.record_map_tree import RecordMapTree
from data_layer.models.helper_functions.components.model_mapping import ModelType


class RecursiveMixin:
    @staticmethod
    def desired_fields_error_handling(desired_fields: Optional[Dict[str, List[str]]] = None) -> None:
        if desired_fields is None:
            return

        plausible_fields = ["block", "card", "page", "site"]

        for key, value in desired_fields.items():  # Use .items() to iterate over the dictionary
            if "children" not in value:
                raise ValueError(f"Missing children in desired fields for {key} model.")
            elif "uuid" not in value:
                raise ValueError(f"Missing uuid in desired fields for {key} model.")
            elif "id" in value:
                raise ValueError(f"ID not retrievable for recursive dictionary.")
            elif "user_id" in value:
                raise ValueError(f"user_id not retrievable for recursive dictionary.")
            elif key not in plausible_fields:
                raise ValueError(f"{key} is not a valid desired field type.")

    def get_record_maps_for_rmt(self, record_map_tree: RecordMapTree, conditions: List[Tuple[str, Any]],
                                desired_fields: Optional[List[str]] = None) -> RecordMapTree:
        for child in record_map_tree.record_map.data['children']:
            try:
                child_record_map = self.get_by_uuid(uuid=child, conditions=conditions, desired_fields=desired_fields)
                record_map_tree.add_child(child_record_map)
            except ValueError as e:
                raise ValueError(f"Error fetching child (uuid: {child}) of RMT: {record_map_tree} in recursive tree "
                                 f"build on model: {self.model}: {e}")

        return record_map_tree

    def get_root_node(self, uuid: str, conditions: List[Tuple[str, Any]], desired_fields: Optional[List[str]] = None) -> RecordMapTree:
        root_record_map = self.get_by_uuid(uuid=uuid, conditions=conditions, desired_fields=desired_fields)
        root_record_map_tree = RecordMapTree(record_map=root_record_map)
        root_record_map_tree = self.get_record_maps_for_rmt(record_map_tree=root_record_map_tree, conditions=conditions,
                                                            desired_fields=desired_fields)

        return root_record_map_tree

    def recursive_function(self, record_map_trees: List[RecordMapTree], conditions: List[Tuple[str, Any]],
                           desired_fields: Optional[List[str]] = None) -> Union[List[RecordMapTree], List]:
        child_record_map_trees = []

        for tree in record_map_trees:
            for child in tree.children:
                child = self.get_record_maps_for_rmt(record_map_tree=child, conditions=conditions,
                                                     desired_fields=desired_fields)
                child_record_map_trees.append(child)

        return child_record_map_trees

    def recursively_build_tree(self, uuid: str, conditions: List[Tuple[str, Any]],
                               desired_fields: Optional[Dict[str, List[str]]] = None,
                               break_point: Optional[ModelType] = None) -> RecordMapTree:
        """
        The break point is the model type in the hierarchy at which we don't get something. If the break point is
        cards, and we start at site, we retrieve all pages for the given site. But don't get any cards.
        """

        self.desired_fields_error_handling(desired_fields=desired_fields)
        root_desired_fields = desired_fields[self.model.to_str()]
        root_record_map_tree = self.get_root_node(uuid=uuid, conditions=conditions, desired_fields=root_desired_fields)
        record_map_trees = [root_record_map_tree]

        while len(record_map_trees) > 0:
            self.model = self.model.get_child_model()
            current_desired_fields = desired_fields[self.model.to_str()]

            if break_point and self.model == break_point.value:
                break
            record_map_trees = self.recursive_function(record_map_trees, conditions=conditions, desired_fields=current_desired_fields)
        return root_record_map_tree

    # def recursive_function(self, record_map_trees: List[RecordMapTree], conditions: List[Tuple[str, Any]],
    #                        parent_model: ModelType, desired_fields: Optional[List[str]] = None)
    #                        -> Union[List[RecordMapTree], List]:
    #     child_record_map_trees = []
    #
    #     for tree in record_map_trees:
    #         parent_uuid = tree.record_map.data['uuid']
    #         for child in tree.children:
    #             child_record_maps = self.get_related(
    #                 related_model=parent_model,
    #                 related_field="uuid",
    #                 related_value=parent_uuid,
    #                 conditions=conditions,
    #                 desired_fields=desired_fields
    #             )
    #
    #             child.populate_children(child_record_maps=child_record_maps)
    #             child_record_map_trees.append(child)
    #     return child_record_map_trees
