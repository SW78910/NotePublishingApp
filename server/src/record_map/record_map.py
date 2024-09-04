from typing import TypeVar, Type, Generic, Dict, Any, Optional, List
from sqlalchemy.inspection import inspect
from schemas.models.model_schema_mapping import ModelSchemaMapping

T = TypeVar('T')


class RecordMap(Generic[T]):
    """
    - This class holds the RecordMap - which is a universal object encapsulating a single
      record of a model type.
    - The record is stored as a dictionary representation of the model instance.
    - We read and write to the database through this RecordMap object.
    - It holds only one record as we aren't batching transactions.
    """

    def __init__(self, model: Type[T]):
        self.model = model
        self.schema_mapping = ModelSchemaMapping.instantiate_enum(model.__name__)
        self.data: Dict[str, Any] = {}

    def validate(self, flexible: bool):
        self.data = self.schema_mapping.validate(self.data, flexible)

    def update(self, updates: Dict[str, Any]):
        self.data.update(updates)
        self.validate(flexible=True)

    def to_model_instance(self) -> T:
        # Create instance with known data, leaving other fields as default
        return self.model(**self.data)

    @classmethod
    def from_model_instance(cls, model: Type[T], instance: T, desired_fields: Optional[List[str]] = None) -> 'RecordMap[T]':
        record_map = cls(model)
        if desired_fields:
            record_map.data = {field: getattr(instance, field) for field in desired_fields if hasattr(instance, field)}
        else:
            record_map.data = {c.name: getattr(instance, c.name) for c in instance.__table__.columns}
        return record_map
