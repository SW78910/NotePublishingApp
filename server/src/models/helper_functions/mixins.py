from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import load_only
from typing import Type, TypeVar, List, Any, Optional, Tuple, Dict
from database import dal
from record_map.record_map_tree import RecordMapTree
from models.model_definition.model_mapping import ModelType

T = TypeVar('T', bound=dal.BASE)


class QueryMixin:
    def filter_one_by_conditions(self, conditions: List[Tuple[str, Any]],
                                 desired_fields: Optional[List[str]] = None) -> Optional[T]:
        """
        Filters the model based on arbitrary keyword arguments (field-value pairs).
        """
        query = self.session.query(self.model.value)
        for field, value in conditions:
            query = query.filter(getattr(self.model.value, field) == value)

        if desired_fields:
            query = query.options(load_only(*desired_fields))

        return query.first()

    def get_related(self, related_model: ModelType, related_field: str, related_value: Any,
                    conditions: List[Tuple[str, Any]], desired_fields: Optional[List[str]] = None) -> List[T]:
        """
        Filters the model based on arbitrary keyword arguments (field-value pairs).
        """
        query = self.session.query(self.model.value).join(related_model.value).filter(
            getattr(related_model.value, related_field) == related_value
        )

        for field, value in conditions:
            query = query.filter(getattr(self.model.value, field) == value)

        if desired_fields:
            query = query.options(load_only(*desired_fields))

        return query.all()

    def check_deleted_missing(self, uuid: str):
        instance = self.session.query(self.model.value).filter_by(uuid=uuid).first()
        if instance:
            raise ValueError(f"{self.model.value.__name__} with uuid {uuid} is marked as deleted.")
        else:
            raise ValueError(f"No {self.model.value.__name__} found with uuid {uuid}")


class TransactionMixin:
    def commit_or_rollback(self):
        try:
            self.session.commit()
        except SQLAlchemyError as e:
            self.session.rollback()
            raise ValueError(f"Database error: {str(e)}")


class RecursiveMixin:
    @staticmethod
    def desired_fields_error_handling(desired_fields: Optional[Dict[List[str]]] = None):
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

    def get_root_node(self, uuid: str, conditions: List[Tuple[str, Any]], desired_fields: Optional[List[str]] = None) -> RecordMapTree:
        root_record_map = self.get_by_uuid(uuid=uuid, conditions=conditions, desired_fields=desired_fields)
        root_record_map_tree = RecordMapTree(record_map=root_record_map)
        root_record_map_tree.populate_children(base_dal=self, conditions=conditions, desired_fields=desired_fields)

    def recursive_function(self, record_map_trees: List[RecordMapTree], conditions: List[Tuple[str, Any]],
                           parent_model: ModelType, desired_fields: Optional[List[str]] = None):
        for tree in record_map_trees:
            parent_uuid = tree.record_map.data['uuid']
            for child in tree.children:
                child.populate_children_via_relations(base_dal=self, conditions=conditions, desired_fields=desired_fields,
                                                      parent_model=parent_model, parent_uuid=parent_uuid)
                record_map_trees.append(child)
            record_map_trees.pop(tree)
        return record_map_trees

    def recursively_build_tree(self, uuid: str, conditions: List[Tuple[str, Any]],
                               desired_fields: Optional[Dict[str, List[str]]] = None,
                               break_point: Optional[ModelType] = None) -> RecordMapTree:
        """
        The break point is the model type in the hierarchy at which we don't get something. If the break point is
        cards, and we start at site, we retrieve all pages for the given site. But don't get any cards.
        """

        self.desired_fields_error_handling(desired_fields=desired_fields)

        root_desired_fields = desired_fields[self.model.to_str]
        root_record_map_tree = self.get_root_node(uuid=uuid, conditions=conditions, desired_fields=root_desired_fields)
        record_map_trees = [root_record_map_tree]

        while len(record_map_trees) > 0:
            parent_model = self.model
            self.model = self.model.get_child_model()
            current_desired_fields = desired_fields[self.model.to_str]

            if break_point and self.model == break_point.value:
                break
            record_map_trees = self.recursive_function(record_map_trees, conditions=conditions,
                                                       desired_fields=current_desired_fields, parent_model=parent_model)
        return root_record_map_tree
