from typing import List, Optional, Union, Tuple, Any
from data_layer.record_map.record_map_tree import RecordMapTree
from data_layer.models.helper_functions.components.core_models.model_mapping import ModelType
from data_layer.models.helper_functions.components.recursive_operations.recursive_operation_type import RecursiveOperationType
from data_layer.models.helper_functions.components.core_models.base_dal import BaseComponentsDAL


class RecursiveOperations(BaseComponentsDAL):
    def __init__(self, model: str, operation_type: str, user_id: int, conditions: Optional[List[Tuple[str, Any]]] = None,
                 break_point: Optional[str] = None):
        super().__init__(model=model)
        self.operation_type: RecursiveOperationType = RecursiveOperationType.instantiate_enum(operation_type=operation_type)
        self.user_id: int = user_id

        if break_point:
            self.break_point: Optional[ModelType] = ModelType.instantiate_enum(table_type=break_point)
        else:
            self.break_point: Optional[ModelType] = None

        if self.operation_type == RecursiveOperationType.GetRecursive:
            self.desired_fields: Optional[List[str]] = None
        else:
            self.desired_fields: Optional[List[str]] = ["uuid", "user_id", "children", "deleted"]

        if conditions:
            self.core_conditions: List[Tuple[str, Any]] = conditions
            self.core_conditions.append(("user_id", self.user_id))
        else:
            self.core_conditions = [("user_id", self.user_id)]
        self.temp_conditions: List[Tuple[str, Any]] = []

    def set_conditions_get_call(self, uuid: str) -> None:
        self.temp_conditions.clear()
        self.temp_conditions = self.core_conditions

        if self.model == ModelType.SITE:
            self.temp_conditions = [t for t in self.temp_conditions if t[0] != "deleted"]
        self.temp_conditions.append(("uuid", uuid))

    def set_conditions_pre_get_children(self) -> None:
        self.temp_conditions.clear()
        self.temp_conditions = dict(self.core_conditions)

        if self.model == ModelType.SITE:
            self.temp_conditions.pop("deleted")
        self.temp_conditions.pop("user_id")
        self.temp_conditions = list(self.temp_conditions.items())

    def get_root_node(self, uuid: str) -> RecordMapTree:
        self.set_conditions_get_call(uuid=uuid)

        if self.operation_type == RecursiveOperationType.GetRecursive:
            root_record_map = self.get_by_conditions(conditions=self.temp_conditions)
        else:
            root_record_map = self.get_desired_fields_by_user_id_and_uuid(conditions=self.temp_conditions, recursive=True,
                                                                          desired_fields=self.desired_fields)
        self.set_conditions_pre_get_children()
        rmt_children = self.get_children(user_id=self.user_id, parent_uuids=root_record_map.schema.children,
                                         conditions=self.temp_conditions, desired_fields=self.desired_fields)

        root_record_map_tree = RecordMapTree(record_map=root_record_map)
        root_record_map_tree.populate_children(child_record_maps=rmt_children)

        return root_record_map_tree

    def recursive_function(self, record_map_trees: List[RecordMapTree]) -> Union[List[RecordMapTree], List]:
        self.set_conditions_pre_get_children()
        child_record_map_trees = []

        for tree in record_map_trees:
            for child in tree.children:
                rmt_children = self.get_children(user_id=self.user_id, parent_uuids=child.schema.children,
                                                 conditions=self.temp_conditions, desired_fields=self.desired_fields)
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

            if self.break_point and self.model == self.break_point:
                break
            record_map_trees = self.recursive_function(record_map_trees=record_map_trees)
        return root_record_map_tree
