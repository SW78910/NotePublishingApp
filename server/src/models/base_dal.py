"""This is the base dal from which all my other models inherit."""
from sqlalchemy.orm import Session
from typing import Type, TypeVar, List, Any, Optional
from database import dal
from server.src.table_map.record_map import RecordMap

T = TypeVar('T', bound=dal.BASE)


class BaseDAL:
    """
    This is the base dal from which all models inherit. It allows you to read
    and write to the database through the RecordMap object.
    """

    def __init__(self, session: Session, model: Type[T]):
        self.session = session
        self.model = model

    def create(self, record_map: RecordMap[T]) -> RecordMap[T]:
        instance = record_map.to_model_instance()
        self.session.add(instance)
        self.session.commit()
        return RecordMap.from_model_instance(self.model, instance)

    def get(self, uuid: str, desired_fields: Optional[List[str]] = None) -> RecordMap[T]:
        instance = self.session.query(self.model).filter_by(uuid=uuid).first()
        if instance:
            return RecordMap.from_model_instance(self.model, instance, desired_fields)
        raise ValueError(f"No {self.model.__name__} instance found with uuid {uuid}")

    def update(self, record_map: RecordMap[T]) -> RecordMap[T]:
        record_map.validate()  # Ensure updated data is valid
        instance = self.session.merge(record_map.to_model_instance())
        self.session.commit()
        return RecordMap.from_model_instance(self.model, instance)

    def delete(self, uuid: str) -> None:
        instance = self.session.query(self.model).filter_by(uuid=uuid).first()
        if instance:
            self.session.delete(instance)
            self.session.commit()
        else:
            raise ValueError(f"No {self.model.__name__} found with uuid {uuid}")

