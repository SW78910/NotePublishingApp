"""This is the base dal from which all my other models inherit."""
from sqlalchemy.orm import Session
from sqlalchemy import update, and_
from typing import Type, TypeVar, List, Any, Optional
from database import dal
from record_map.record_map import RecordMap
from sqlalchemy.exc import SQLAlchemyError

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
        try:
            record_map.validate(flexible=False)  # Strict validation for creation
            instance = record_map.to_model_instance()
            self.session.add(instance)
            self.session.commit()
            return RecordMap.from_model_instance(self.model, instance)
        except SQLAlchemyError as e:
            self.session.rollback()
            raise ValueError(f"Database error occurred: {str(e)}")

    def get(self, uuid: str, desired_fields: Optional[List[str]] = None) -> RecordMap[T]:
        instance = self.session.query(self.model).filter_by(uuid=uuid, deleted=False).first()
        if instance:
            return RecordMap.from_model_instance(self.model, instance, desired_fields)  # type: ignore

        instance = self.session.query(self.model).filter_by(uuid=uuid).first()
        if instance:
            raise ValueError(f"{self.model.__name__} instance with uuid {uuid} is marked as deleted.")
        raise ValueError(f"No {self.model.__name__} instance found with uuid {uuid}")

    def update(self, record_map: RecordMap[T]) -> bool:
        record_map_data = record_map.data
        if 'id' in record_map_data:
            raise ValueError("Cannot change ID.")

        try:
            record_map.validate(flexible=True)
            update_dict = {k: v for k, v in record_map_data.items() if k != 'uuid'}

            result = self.session.execute(
                update(self.model)
                .where(and_(self.model.uuid == record_map.data['uuid'], self.model.deleted == False))
                .values(**update_dict)
            )

            if result.rowcount == 0:
                instance = self.session.query(self.model).filter_by(uuid=record_map.data['uuid']).first()
                if instance:
                    raise ValueError(f"{self.model.__name__} with uuid {record_map.data['uuid']} is marked as deleted.")
                else:
                    raise ValueError(f"No {self.model.__name__} found with uuid {record_map.data['uuid']}")

            self.session.commit()
            return True

        except SQLAlchemyError as e:
            self.session.rollback()
            raise ValueError(f"Database error occurred: {str(e)}")

    def delete(self, uuid: str) -> None:
        instance = self.session.query(self.model).filter_by(uuid=uuid).first()
        if instance:
            self.session.delete(instance)
            self.session.commit()
        else:
            raise ValueError(f"No {self.model.__name__} found with uuid {uuid}")

