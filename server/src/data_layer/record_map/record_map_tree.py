"""This method defines the RecordMapTree class."""
from data_layer.record_map.record_map import RecordMap
from typing import TypeVar, List, Tuple, Any, Dict, Optional
from data_layer.models.helper_functions.components.core_models.model_mapping import ModelType


class RecordMapTree:
    """
    Our RecordMapTree class defines a tree of record maps. This tree represents a real object hierarchy - e.g.
    Spaces > Pages > Cards. The tree can start and stop at any model level. It's a bidirectional tree, although
    right now we only need to traverse it downwards.
    """
    def __init__(self, record_map: RecordMap):
        """
        The constructor for the RMT class.
        """
        self.record_map: RecordMap = record_map
        self.parent: Optional[RecordMapTree] = None
        self.children: [RecordMapTree] = []

    def add_child(self, child: 'RecordMapTree'):
        """
        Add a child RecordMapTree node to a RecordMapTree object. We set the parent as we do this.
        """
        child.parent = self
        self.children.append(child)

    def populate_children(self, child_record_maps: List[RecordMap]) -> 'RecordMapTree':
        """
        This allows us to populate children on a RecordMapTree object.
        """
        for child in child_record_maps:
            child_record_map_tree = RecordMapTree(record_map=child)
            self.add_child(child_record_map_tree)

        return self

    def traverse_to_flat_dict(self) -> List[Dict]:
        """
        Recursively flattens the RecordMapTree (RMT) object and its children into a list of dictionaries.

        This method traverses the hierarchical structure of the RecordMapTree, starting from the root node and visiting
        each child in depth-first order. Each node in the tree is serialized into a dictionary and added to a flat list,
        effectively flattening the hierarchical structure into a single-level list. This structure makes it easy to
        iterate over all nodes without needing to traverse the tree again.

        Steps -

        1. Schema Validation: Ensures the schema has the required fields for traversal by calling `check_schema_presence`.

        2. Serialize Current Node: The method serializes the current node’s data using `model_dump` to create a
           dictionary containing:
           - `uuid`: The unique identifier of the node.
           - `table`: The model type of the node (e.g., "site", "page").
           - `record`: The serialized data of the node.

           This dictionary is added to the flat list.

        3. Recursive Traversal of Children:
           - For each child in `self.children`, the method calls `traverse_to_flat_dict` recursively.
           - Each recursive call returns a flat list of dictionaries representing the child node and all its descendants.
           - The returned list is merged into the current node's flat list using `flat_cache.extend(child_list)`.

        4. Depth-First Order:
           - The method processes the current node first, serializing and adding its data to the flat list.
           - It then traverses all child nodes recursively, ensuring that descendants are processed in a depth-first order.
           - This ordering means each branch of the tree is fully explored before moving to sibling nodes.

        Result:
        - The final result is a flat list of dictionaries, where each dictionary represents a node in the hierarchy.
        - Each node is serialized with its `uuid`, `table`, and `record`, preserving the essential data of the hierarchy
          in a flattened format.
        """
        self.record_map.check_schema_presence(schema_type="get")

        flat_cache = []

        # Serialize the current node's data and add it to the flat cache
        node_data = self.record_map.schema.model_dump(mode="json")
        flat_dict = {"uuid": self.record_map.schema.uuid, "table": self.record_map.model.to_str(),
                     "record": node_data}
        flat_cache.append(flat_dict)

        # Recursively traverse children and add them to the flat cache
        for child in self.children:
            child_list = child.traverse_to_flat_dict()
            flat_cache.extend(child_list)

        return flat_cache

    # def traverse_to_nested_dict(self) -> Dict:
    #     """
    #     Traverse the RecordMapTree starting from the root node and return a nested dictionary
    #     with the structure where the root node is singular and subsequent nodes are nested under
    #     plural keys.
    #     """
    #     self.record_map.check_schema_presence(schema_type="get")
    #
    #     # Get the singular name of the current node
    #     node_type = self.record_map.model.to_str()
    #
    #     # Serialize the current node's data
    #     node_data = self.record_map.schema.model_dump(mode="json")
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
    #             child_dict = child.traverse_to_dict()
    #             # Extract child data from the returned dict
    #             child_data = child_dict[child.record_map.model.to_str()]
    #             children_list.append(child_data)
    #         # Assign children to the current node's data under the plural key
    #         node_data[children_key] = children_list
    #
    #     # Return the node data wrapped under the singular node key
    #     return {node_type: node_data}
