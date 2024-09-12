from sqlalchemy.orm import load_only
from typing import TypeVar, List, Any, Optional, Tuple
from database import dal
from models.helper_functions.model_mapping import ModelType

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

    # def get_related(self, related_model: ModelType, related_field: str, related_value: Any,
    #                 conditions: List[Tuple[str, Any]], desired_fields: Optional[List[str]] = None) -> List[T]:
    #     """
    #     Filters the model based on arbitrary keyword arguments (field-value pairs).
    #     """
    #     query = self.session.query(self.model.value).join(related_model.value).filter(
    #         getattr(related_model.value, related_field) == related_value
    #     )
    #
    #     for field, value in conditions:
    #         query = query.filter(getattr(self.model.value, field) == value)
    #
    #     if desired_fields:
    #         query = query.options(load_only(*desired_fields))
    #
    #     return query.all()

    def check_deleted_missing(self, uuid: str):
        instance = self.session.query(self.model.value).filter_by(uuid=uuid).first()
        if instance:
            raise ValueError(f"{self.model.value.__name__} with uuid {uuid} is marked as deleted.")
        else:
            raise ValueError(f"No {self.model.value.__name__} found with uuid {uuid}")
