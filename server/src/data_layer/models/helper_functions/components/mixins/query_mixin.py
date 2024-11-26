"""Defines methods used when querying that the base dal can call."""
from typing import TypeVar, List, Any, Optional, Tuple
from data_layer.database import dal
from data_layer.models.helper_functions.components.core_models.model_mapping import ModelType
from errors.transaction_conflict_error import TransactionConflictError

T = TypeVar('T', bound=dal.BASE)


class QueryMixin:
    @staticmethod
    def check_core_get_conditions(conditions: List[Tuple[str, Any]], model_type: ModelType) -> List[Tuple[str, Any]]:
        """
        This method takes in a list of conditions and a model and checks them. It ensures deleted isn't a condition
        if the model is site, and ensures that 'uuid' and 'user_id' are in the conditions list.
        """
        condition_fields = []
        for key, value in conditions:
            condition_fields.append(key)

        if model_type.to_str() == "site":
            if "deleted" in condition_fields:
                raise ValueError("Error - deleted present in conditions in site model - site has no deleted field.")

        if "uuid" not in condition_fields:
            raise ValueError("Error - uuid not present in conditions - uuid must be present.")
        if "user_id" not in condition_fields:
            raise ValueError("Error - user_id not present in conditions - user_id must be present.")

        return conditions

    @staticmethod
    def check_core_get_all_conditions(conditions: List[Tuple[str, Any]], model_type: ModelType) -> List[Tuple[str, Any]]:
        """
        This method takes in a list of conditions and a model and checks them. It ensures deleted isn't a condition
        if the model is site, and ensures that 'user_id' is in the conditions list.
        """
        condition_fields = []
        for key, value in conditions:
            condition_fields.append(key)

        if model_type.to_str() == "site":
            if "deleted" in condition_fields:
                raise ValueError("Error - deleted present in conditions in site model - site has no deleted field.")
        if "user_id" not in condition_fields:
            raise ValueError("Error - user_id not present in conditions - user_id must be present.")

        return conditions

    def desired_fields_error_handling(self, desired_fields: List[str], recursive: bool = False) -> None:
        """
        This method does the necessary checks on desired_fields.
        """
        if "children" not in desired_fields and recursive is True:
            raise ValueError(f"Missing children in desired fields for the {self.model} model.")
        elif "uuid" not in desired_fields:
            raise ValueError(f"Missing uuid in desired fields for {self.model} model.")
        elif "id" in desired_fields:
            raise ValueError(f"ID not retrievable in desired fields.")
        elif "user_id" not in desired_fields:
            raise ValueError(f"Missing user_id in desired fields for {self.model} model.")
        elif "version" not in desired_fields:
            raise ValueError(f"Missing version in desired fields for {self.model} model.")

    def filter_one_by_conditions(self, conditions: List[Tuple[str, Any]],
                                 desired_fields: Optional[List[str]] = None) -> Optional[T]:
        """
        Filters the model based on arbitrary keyword arguments (field-value pairs). Returns just one instance.
        Throws an error if nothing is returned.
        """
        query = self.session.query(self.model.value)

        for field, value in conditions:
            if hasattr(self.model.value, field):
                query = query.filter(getattr(self.model.value, field) == value)
            else:
                raise ValueError(f"Wrong conditions field - {self.model.value} doesn't have the {field} attribute.")

        if desired_fields:
            attrs = []
            for field in desired_fields:
                attr = getattr(self.model.value, field, None)
                if attr is None:
                    raise ValueError(f"Field '{field}' is not an attribute of '{self.model.value.__name__}'.")
                attrs.append(attr)

            query = query.with_entities(*attrs)

        return query.one()

    def filter_all_by_conditions(self, conditions: List[Tuple[str, Any]]) -> List[T]:
        """
        Filters the model based on arbitrary keyword arguments (field-value pairs). Returns all instances.
        """
        query = self.session.query(self.model.value)
        for field, value in conditions:
            if hasattr(self.model.value, field):
                query = query.filter(getattr(self.model.value, field) == value)
            else:
                raise ValueError(f"Wrong conditions field - {self.model.value} doesn't have the {field} attribute.")

        return query.all()

    def missing_checks(self, user_id: int, uuid: str, version_pre_change: Optional[int] = None):
        """
        This method is called if a component isn't found. It diagnoses the reason for the model instance being missing.

        We also make sure to not do the deleted check on the site model.
        """
        instance = self.session.query(self.model.value).filter_by(uuid=uuid).one_or_none()

        if instance:
            if version_pre_change:
                if instance.version != version_pre_change:
                    raise TransactionConflictError(f"Instance version - {instance.version} doesn't equal record "
                                                   f"version pre the change - {version_pre_change}.")
            if instance.user_id != user_id:
                raise ValueError(
                    f"{self.model.value.__name__} instance with uuid {uuid} doesn't belong to user {user_id}.")
            elif instance.user_id == user_id and instance.deleted is True and self.model != ModelType.SITE:
                raise ValueError(f"{self.model.value.__name__} instance with uuid {uuid} is marked as deleted.")
            else:
                raise ValueError(
                    f"{self.model.value.__name__} instance with uuid {uuid} is found, not deleted, belongs "
                    f"to user, but is still failing the get call - cause unknown.")
        else:
            raise ValueError(f"No {self.model.value.__name__} instance found with uuid {uuid}")
