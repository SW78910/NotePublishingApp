from sqlalchemy.orm import load_only
from typing import TypeVar, List, Any, Optional, Tuple, Dict
from data_layer.database import dal

T = TypeVar('T', bound=dal.BASE)


class QueryMixin:
    class QueryMixin:
        def desired_fields_error_handling(self, desired_fields: Dict[str, List[str]], recursive: bool = False) -> None:
            if "children" not in desired_fields and recursive is True:
                raise ValueError(f"Missing children in desired fields for the {self.model} model.")
            elif "uuid" not in desired_fields:
                raise ValueError(f"Missing uuid in desired fields for {self.model} model.")
            elif "id" in desired_fields:
                raise ValueError(f"ID not retrievable in desired fields.")
            elif "user_id" not in desired_fields:
                raise ValueError(f"Missing user_id in desired fields for {self.model} model.")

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

            return query.one()

        def missing_checks(self, user_id: int, uuid: str):
            instance = self.session.query(self.model.value).filter_by(uuid=uuid).first()
            if instance:
                if instance.user_id != user_id:
                    raise ValueError(f"{self.model.value.__name__} instance with uuid {uuid} doesn't belong to user {user_id}.")
                elif instance.user_id == user_id and instance.deleted is True:
                    raise ValueError(f"{self.model.value.__name__} instance with uuid {uuid} is marked as deleted.")
                else:
                    raise ValueError(f"{self.model.value.__name__} instance with uuid {uuid} is found, not deleted, belongs "
                                     f"to user, but is still failing tests.")
            else:
                raise ValueError(f"No {self.model.value.__name__} instance found with uuid {uuid}")
