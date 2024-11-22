"""This file is responsible for recursive operations."""
from typing import List, Optional, Union, Tuple, Any
from data_layer.record_map.record_map_tree import RecordMapTree
from data_layer.models.helper_functions.components.core_models.model_mapping import ModelType
from data_layer.models.helper_functions.components.recursive_operations.recursive_operation_type import RecursiveOperationType
from data_layer.models.helper_functions.components.core_models.base_dal import BaseComponentsDAL
from sqlalchemy.orm import Session


class RecursiveOperations(BaseComponentsDAL):
    """
    Responsible for recursive operations - looping down the components and fetching a hierarchical tree of objects
    (e.g. Site, Spaces, Pages, Cards, Blocks). This class inherits from the base dal, so we can use the two
    interchangeably.

    Crucially, we can recursively create a tree from only non deleted items, or deleted or non deleted items. We can't
    create a tree of only deleted items however, as we wouldn't be able to loop and get to the deleted items in the
    lower models.
    """
    def __init__(self, model: str, operation_type: str, user_id: int, break_point: Optional[ModelType] = None,
                 check_deleted: bool = False, session: Optional[Session] = None) -> None:
        """
        The constructor method for the class. The break point is optional and is the point at which the tree stops. The
        check_deleted bool we set to true if we want the tree to include deleted items. The session param we use if
        we want to pass in the session to be used in the base dal.
        """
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
            self.core_desired_fields: Optional[List[str]] = ["uuid", "user_id", "version", "parent_uuid", "children",
                                                             "deleted", "deleted_at", "deleted_by_parent"]
        self.temp_desired_fields: List[str] = []

        if check_deleted is True:
            self.core_conditions = [("user_id", self.user_id)]
        elif check_deleted is False:
            self.core_conditions = [("user_id", self.user_id), ("deleted", False)]
        self.temp_conditions: List[Tuple[str, Any]] = []

    def setup_conditions_pre_get_call(self, uuid: str) -> None:
        """
        This method sets the correct conditions before the get call when getting the root node. This ensures the root
        node uuid is in the conditions, and removes deleted if the model is site.
        """
        if self.model == ModelType.SITE:
            self.temp_conditions = [t for t in self.core_conditions if t[0] != "deleted"]
        else:
            self.temp_conditions = self.core_conditions.copy()
        self.temp_conditions.append(("uuid", uuid))

    def setup_desired_fields_pre_get_call(self) -> None:
        """
        This method sets the desired fields before the get call when getting the root node. If this is a get recursive
        type, we automatically set desired fields to None as get calls are meant to return full instances.

        If this isn't a get call, we also ensure the intricacies of site and block models are respected in terms of the
        desired fields.

        """
        if self.operation_type == RecursiveOperationType.GetRecursive:
            self.temp_desired_fields = None
        else:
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

    def setup_conditions_pre_get_children(self) -> None:
        """
        This method sets the conditions before our get_children call. We remove user_id as this is passed into
        get_children in the method arguments. If the length of temporary conditions is 0, we set it to None so
        get_children skips that whole logic.
        """
        self.temp_conditions = [t for t in self.core_conditions if t[0] != "user_id"]

        if len(self.temp_conditions) == 0:
            self.temp_conditions = None

    def setup_desired_fields_pre_get_children(self) -> None:
        """
        This method sets the desired fields before our get_children call. We skip this if this is a get_recursive call.
        If not, we account for the intricacies of card and block, as the children of both these models are blocks,
        which have a unique model.
        """
        if self.operation_type == RecursiveOperationType.GetRecursive:
            self.temp_desired_fields = None
        else:
            self.temp_desired_fields.clear()
            self.temp_desired_fields = self.core_desired_fields.copy()

            if self.model == ModelType.BLOCK or self.model == ModelType.CARD:
                self.temp_desired_fields.remove("parent_uuid")
                self.temp_desired_fields.append("parent_block_uuid")
                self.temp_desired_fields.append("parent_card_uuid")

    def get_root_node(self, uuid: str) -> RecordMapTree:
        """
        This method gets the root node in the tree. We first set the conditions/desired fields. Then depending on the
        operation type we either get by conditions, or by desired fields. We then set up the conditions/desired fields
        for the get_children call, and populate the record map tree for our root node with the result of the
        get_children call.
        """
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
        """
        This is the recursive function that we continually call which takes in a list of record map trees and populates
        the children for each. If the record map trees passed in don't have children, we just return an array. If not,
        we return the new record map trees to populate.
        """
        self.setup_conditions_pre_get_children()
        self.setup_desired_fields_pre_get_children()
        child_record_map_trees = []

        for tree in record_map_trees:
            for child in tree.children:
                rmt_children = self.get_children(user_id=self.user_id, child_uuids=child.record_map.schema.children,
                                                 conditions=self.temp_conditions,
                                                 desired_fields=self.temp_desired_fields)

                child.populate_children(child_record_maps=rmt_children)
                child_record_map_trees.append(child)

        return child_record_map_trees

    def recursively_build_tree(self, uuid: str) -> RecordMapTree:
        """
        The break point is the model type in the hierarchy at which we want to stop. If break point is space
        then you'll loop through sites and retrieve spaces. The Break point can't be 'site' or 'block'. This method
        continually loops through starting from the root node and creates the record map tree. It then returns the root
        node for the tree.
        """
        root_record_map_tree = self.get_root_node(uuid=uuid)
        record_map_trees = [root_record_map_tree]

        while len(record_map_trees) > 0:
            if self.break_point and self.model.get_child_model() == self.break_point:
                break
            self.model = self.model.get_child_model()
            record_map_trees = self.recursive_function(record_map_trees=record_map_trees)
        return root_record_map_tree
