from typing import Dict, Any, Optional, List, Type
from data_layer.models.helper_functions.components.model_mapping import ModelType
from data_layer.schemas.models.model_schema_mapping import ModelSchemaMapping, ModelOperationType, SchemaTypes, Schemas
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
        self.model: ModelType = model
        self.parent_schema_class: ModelSchemaMapping = ModelSchemaMapping.instantiate_enum(model_type=model.to_str())
        self.schema: Optional[Schemas] = None

    def populate(self, data: Dict[str, Any], operation_type: ModelOperationType) -> None:
        schema_class = self.parent_schema_class.value.return_schema(operation_type=operation_type)
        self.schema = schema_class.model_validate(data)

    def update(self, updates: Dict[str, Any]) -> None:
        if self.schema is None:
            raise ValueError("self.schema is None: Must have a schema in the RecordMap before you can update it.")

        current_data = self.schema.model_dump()
        current_data.update(updates)
        self.schema = type(self.schema).model_validate(current_data)

    # def to_model_instance(self) -> dal.BASE:
    #     return self.model.value(**self.schema.model_dump())

    @classmethod
    def from_model_instance(cls, model: ModelType, instance: dal.BASE, operation_type: str) -> 'RecordMap':
        record_map = cls(model=model)
        schema_class = record_map.parent_schema_class.value.return_schema(operation_type=operation_type)
        record_map.schema = schema_class.model_validate(instance)
        return record_map

    def __repr__(self) -> str:
        return f"<RecordMap(model={self.model.value.__name__}, data={self.data})>"
