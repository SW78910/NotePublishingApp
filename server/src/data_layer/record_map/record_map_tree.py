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

    def traverse_to_flat_dict(self) -> Dict:
        """
        Recursively creates a flat dictionary representation of the RecordMapTree (RMT) object and its children.

        This method flattens the RMT hierarchy into a single dictionary where each node’s data is stored under a key
        defined by its model type and UUID. The method performs a deep recursive traversal, serializing each node's
        data before moving to its children, ensuring all nodes are represented in the final flat dictionary.

        Steps:

        1. **Schema Validation**: Ensures the schema has the required fields for traversal using `check_schema_presence`.

        2. **Current Node Key and Data**: The current node’s model type and UUID form a unique key (e.g., "site_uuid").
           The node's data is serialized and stored in `flat_dict` under this key.

        3. **Recursive Traversal of Children**:
           - The method iterates over `self.children` and calls `traverse_to_flat_dict` recursively on each child.
           - Each recursive call creates a `flat_dict` for that child and its descendants, continuing until reaching
             leaf nodes (nodes without children).
           - When each child completes, its returned dictionary (`child_dict`) is merged back into the current `flat_dict`
             using `flat_dict.update(child_dict)`, building the flat representation step-by-step up the call stack.

        4. **Depth-First Order**: The recursion processes the root node first, followed by its children in a depth-first
           order. This ordering ensures that each level is fully processed before moving to sibling nodes.

        **Result**:
        - The final flat dictionary contains each node's data in a depth-first order, identified by unique keys.
        - This structure preserves the hierarchy while offering efficient, flattened access to any node by key.
        """
        self.record_map.check_schema_presence(schema_type="get")

        flat_dict = {}

        # Define the key as <model>_uuid
        node_type = self.record_map.model.to_str()
        node_key = f"{node_type} - {self.record_map.schema.uuid}"  # e.g., "site_uuid" or "page_uuid"

        # Serialize the current node's data and add it to the flat dictionary
        node_data = self.record_map.schema.model_dump(mode="json")
        flat_dict[node_key] = node_data

        # Recursively traverse children and update the flat dictionary
        for child in self.children:
            child_dict = child.traverse_to_flat_dict()
            flat_dict.update(child_dict)  # Merge each child's dictionary into the flat dictionary

        return flat_dict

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
