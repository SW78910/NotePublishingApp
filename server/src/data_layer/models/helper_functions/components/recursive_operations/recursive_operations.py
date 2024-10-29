from typing import List, Optional, Union, Tuple, Any
from data_layer.record_map.record_map_tree import RecordMapTree
from data_layer.models.helper_functions.components.core_models.model_mapping import ModelType
from data_layer.models.helper_functions.components.recursive_operations.recursive_operation_type import RecursiveOperationType
from data_layer.models.helper_functions.components.core_models.base_dal import BaseComponentsDAL
from sqlalchemy.orm import Session


class RecursiveOperations(BaseComponentsDAL):
    def __init__(self, model: str, operation_type: str, user_id: int, break_point: Optional[ModelType] = None,
                 check_deleted: bool = False, session: Optional[Session] = None) -> None:
        super().__init__(model=model, session=session)
        self.operation_type: RecursiveOperationType = RecursiveOperationType.instantiate_enum(operation_type=operation_type)
        self.user_id: int = user_id

        if break_point:
            self.break_point: Optional[ModelType] = break_point
        else:
            self.break_point: Optional[ModelType] = None

        if self.operation_type == RecursiveOperationType.GetRecursive:
            self.core_desired_fields: Optional[List[str]] = None
        else:
            self.core_desired_fields: Optional[List[str]] = ["uuid", "user_id", "parent_uuid", "children", "deleted",
                                                             "deleted_at", "deleted_by_parent"]
        self.temp_desired_fields: List[str] = []

        if check_deleted is True:
            self.core_conditions = [("user_id", self.user_id)]
        elif check_deleted is False:
            self.core_conditions = [("user_id", self.user_id), ("deleted", False)]
        self.temp_conditions: List[Tuple[str, Any]] = []

    def setup_conditions_pre_get_call(self, uuid: str) -> None:
        if self.model == ModelType.SITE:
            self.temp_conditions = [t for t in self.core_conditions if t[0] != "deleted"]
        else:
            self.temp_conditions = self.core_conditions.copy()
        self.temp_conditions.append(("uuid", uuid))

    def setup_desired_fields_pre_get_call(self) -> None:
        if self.operation_type != RecursiveOperationType.GetRecursive:
            self.temp_desired_fields.clear()
            self.temp_desired_fields = self.core_desired_fields.copy()

            if self.model == ModelType.SITE:
                self.temp_desired_fields.remove("parent_uuid")
                self.temp_desired_fields.remove("deleted")
                self.temp_desired_fields.remove("deleted_at")
                self.temp_desired_fields.remove("deleted_by_parent")

            if self.model == ModelType.BLOCK:
                self.temp_desired_fields.remove("parent_uuid")
                self.temp_desired_fields.append("parent_block_uuid")
                self.temp_desired_fields.append("parent_card_uuid")

        elif self.operation_type == RecursiveOperationType.GetRecursive:
            self.temp_desired_fields = None

    def setup_conditions_pre_get_children(self) -> None:
        self.temp_conditions = [t for t in self.core_conditions if t[0] != "user_id"]

        if len(self.temp_conditions) == 0:
            self.temp_conditions = None

    def setup_desired_fields_pre_get_children(self) -> None:
        if self.operation_type != RecursiveOperationType.GetRecursive:
            self.temp_desired_fields.clear()
            self.temp_desired_fields = self.core_desired_fields.copy()

            if self.model == ModelType.BLOCK or self.model == ModelType.CARD:
                self.temp_desired_fields.remove("parent_uuid")
                self.temp_desired_fields.append("parent_block_uuid")
                self.temp_desired_fields.append("parent_card_uuid")
        elif self.operation_type == RecursiveOperationType.GetRecursive:
            self.temp_desired_fields = None

    def get_root_node(self, uuid: str) -> RecordMapTree:
        self.setup_conditions_pre_get_call(uuid=uuid)
        self.setup_desired_fields_pre_get_call()

        if self.operation_type == RecursiveOperationType.GetRecursive:
            root_record_map = self.get_one_by_conditions(conditions=self.temp_conditions)
        else:
            root_record_map = self.get_desired_fields_by_user_id_and_uuid(conditions=self.temp_conditions, recursive=True,
                                                                          desired_fields=self.temp_desired_fields)
        self.setup_conditions_pre_get_children()
        self.setup_desired_fields_pre_get_children()
        rmt_children = self.get_children(user_id=self.user_id, child_uuids=root_record_map.schema.children,
                                         conditions=self.temp_conditions, desired_fields=self.temp_desired_fields)
        root_record_map_tree = RecordMapTree(record_map=root_record_map)
        root_record_map_tree.populate_children(child_record_maps=rmt_children)

        return root_record_map_tree

    def recursive_function(self, record_map_trees: List[RecordMapTree]) -> Union[List[RecordMapTree], List]:
        self.setup_conditions_pre_get_children()
        self.setup_desired_fields_pre_get_children()
        child_record_map_trees = []

        for tree in record_map_trees:
            for child in tree.children:
                rmt_children = self.get_children(user_id=self.user_id, child_uuids=child.record_map.schema.children,
                                                 conditions=self.temp_conditions, desired_fields=self.temp_desired_fields)
                child.populate_children(child_record_maps=rmt_children)
                child_record_map_trees.append(child)

        return child_record_map_trees

    def recursively_build_tree(self, uuid: str) -> RecordMapTree:
        """
        The break point is the model type in the hierarchy at which we want to stop. If break point is space
        then you'll loop through sites and retrieve spaces. Break point can't be block or site.
        """
        root_record_map_tree = self.get_root_node(uuid=uuid)
        record_map_trees = [root_record_map_tree]

        while len(record_map_trees) > 0:
            if self.break_point and self.model.get_child_model() == self.break_point:
                break
            self.model = self.model.get_child_model()

            record_map_trees = self.recursive_function(record_map_trees=record_map_trees)
        return root_record_map_tree
