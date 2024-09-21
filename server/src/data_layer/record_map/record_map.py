from typing import Dict, Any, Optional, List
from data_layer.models.helper_functions.components.model_mapping import ModelType
from data_layer.schemas.models.model_schema_mapping import ModelSchemaMapping
from data_layer.database import dal


class RecordMap:
    """
    - This class holds the RecordMap - which is a universal object encapsulating a single
      record of a model type.
    - The record is stored as a dictionary representation of the model instance.
    - We read and write to the database through this RecordMap object.
    - It holds only one record as we aren't batching transactions.
    """

    def __init__(self, model: ModelType):
        self.model = model
        self.schema_mapping = ModelSchemaMapping.instantiate_enum(model.value.__name__)
        self.data: Dict[str, Any] = {}

    def validate(self, flexible: bool):
        self.data = self.schema_mapping.validate(self.data, flexible)

    def validate_has_uuid(self) -> None:
        if 'uuid' not in self.data:
            raise ValueError("UUID not present in record map - UUID needed for operation.")

    def validate_has_no_id(self) -> None:
        if 'id' in self.data:
            raise ValueError("ID present in record map - cannot change ID.")

    def update(self, updates: Dict[str, Any]):
        self.data.update(updates)
        self.validate(flexible=True)

    def to_model_instance(self) -> dal.BASE:
        return self.model.value(**self.data)

    @classmethod
    def from_model_instance(cls, model: ModelType, instance: dal.BASE, desired_fields: Optional[List[str]] = None) -> 'RecordMap':
        record_map = cls(model)
        if desired_fields:
            record_map.data = {field: getattr(instance, field) for field in desired_fields if hasattr(instance, field)}
        else:
            record_map.data = {c.name: getattr(instance, c.name) for c in instance.__table__.columns}
        return record_map

    def __repr__(self) -> str:
        return f"<RecordMap(model={self.model.value.__name__}, data={self.data})>"
