from data_layer.record_map.record_map import RecordMap
from typing import TypeVar, List, Tuple, Any, Dict, Optional
from data_layer.models.helper_functions.components.core_models.model_mapping import ModelType


class RecordMapTree:
    def __init__(self, record_map: RecordMap):
        self.record_map: RecordMap = record_map
        self.parent: Optional[RecordMapTree] = None
        self.children: [RecordMapTree] = []

    def add_child(self, child: 'RecordMapTree'):
        """ Add a child RecordMapTree node. """
        child.parent = self
        self.children.append(child)

    def populate_children(self, child_record_maps: List[RecordMap]) -> 'RecordMapTree':
        for child in child_record_maps:
            child_record_map_tree = RecordMapTree(record_map=child)
            self.add_child(child_record_map_tree)

        return self

    def traverse_to_flat_dict(self) -> Dict:
        self.record_map.check_schema_presence(schema_type="get")

        flat_dict = {}

        # Define the key as <model>_uuid
        node_type = self.record_map.model.to_str()
        node_key = f"{node_type}_{self.record_map.schema.uuid}"  # e.g., "site_uuid" or "page_uuid"

        # Serialize the current node's data and add it to the flat dictionary
        node_data = self.record_map.schema.model_dump(mode="json")
        flat_dict[node_key] = node_data

        # Recursively traverse children and update the flat dictionary
        for child in self.children:
            child_dict = child.traverse_to_flat_dict()
            flat_dict.update(child_dict)  # Merge each child's dictionary into the flat dictionary

        return flat_dict

    def traverse_to_nested_dict(self) -> Dict:
        """
        Traverse the RecordMapTree starting from the root node and return a nested dictionary
        with the structure where the root node is singular and subsequent nodes are nested under
        plural keys.
        """
        self.record_map.check_schema_presence(schema_type="get")

        # Get the singular name of the current node
        node_type = self.record_map.model.to_str()

        # Serialize the current node's data
        node_data = self.record_map.schema.model_dump(mode="json")

        # Get the child model (e.g., from site to space, from space to page)
        child_model = self.record_map.model.get_child_model()

        if self.children:
            # Use plural key for child nodes
            children_key = child_model.to_str_plural()
            # Recursively traverse children
            children_list = []
            for child in self.children:
                child_dict = child.traverse_to_dict()
                # Extract child data from the returned dict
                child_data = child_dict[child.record_map.model.to_str()]
                children_list.append(child_data)
            # Assign children to the current node's data under the plural key
            node_data[children_key] = children_list

        # Return the node data wrapped under the singular node key
        return {node_type: node_data}

    # def traverse_to_dict_and_update_deleted(self, deleted_update: bool) -> Dict:
    #     """
    #     Traverse the RecordMapTree starting from the root node and return a nested dictionary
    #     with the structure where the root node is singular and subsequent nodes are nested under
    #     plural keys. It also updates the 'deleted' field of each node (except 'site') to 'deleted_update'.
    #     """
    #     self.record_map.check_schema_presence(schema_type="get")
    #
    #     # Get the singular name of the current node
    #     node_type = self.record_map.model.to_str()
    #
    #     # Serialize the current node's data
    #     node_data = self.record_map.schema.model_dump(mode="json")
    #
    #     # Update 'deleted' field if the model is not 'SITE'
    #     if self.record_map.model != ModelType.SITE:
    #         node_data['deleted'] = deleted_update
    #
    #     # Get the child model (e.g., from site to space, from space to page)
    #     child_model = self.record_map.model.get_child_model()
    #
    #     if self.children:
    #         # Use plural key for child nodes
    #         children_key = child_model.to_str_plural()
    #         # Recursively traverse children
    #         children_list = []
    #         for child in self.children:
    #             child_dict = child.traverse_to_dict_and_update_deleted(deleted_update=deleted_update)
    #             # Extract child data from the returned dict
    #             child_data = child_dict[child.record_map.model.to_str()]
    #             children_list.append(child_data)
    #         # Assign children to the current node's data under the plural key
    #         node_data[children_key] = children_list
    #
    #     # Return the node data wrapped under the singular node key
    #     return {node_type: node_data}

