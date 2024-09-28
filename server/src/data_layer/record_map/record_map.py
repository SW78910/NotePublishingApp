from typing import Dict, Any, Optional
from data_layer.models.helper_functions.components.model_mapping import ModelType
from data_layer.schemas.components.models.model_schema_mapping import ModelSchemaMapping, ModelOperationType, Schemas, \
    CreateSchemas, UpdateSchemas, GetSchemas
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
        self.parent_schema_class: ModelSchemaMapping = ModelSchemaMapping.instantiate_enum(model_type=self.model.to_str())
        self.schema: Optional[Schemas] = None

    def populate(self, data: Dict[str, Any], operation_type: str) -> None:
        model_operation_type = ModelOperationType.instantiate_enum(operation_type=operation_type)
        schema_class = self.parent_schema_class.value.return_schema(operation_type=model_operation_type)
        self.schema = schema_class.model_validate(data)

    # def update(self, updates: Dict[str, Any]) -> None:
    #     self.check_schema_presence(schema_type="update")
    #     current_data = self.schema.model_dump(exclude={'uuid', 'uuid'}, exclude_none=True)
    #     current_data.update(updates)
    #     self.schema = type(self.schema).model_validate(current_data)

    def check_schema_presence(self, schema_type: str) -> None:
        if self.schema is None:
            raise ValueError("self.schema is None - must have a schema in the RecordMap.")

        model_operation_type = ModelOperationType.instantiate_enum(operation_type=schema_type)
        if model_operation_type.value == "UPDATE":
            if not isinstance(self.schema, UpdateSchemas):
                raise ValueError("RecordMap schema isn't an update schema type.")
        if model_operation_type.value == "GET":
            if not isinstance(self.schema, GetSchemas):
                raise ValueError("RecordMap schema isn't a get schema type.")
        if model_operation_type.value == "CREATE":
            if not isinstance(self.schema, CreateSchemas):
                raise ValueError("RecordMap schema isn't a create schema type.")

    @classmethod
    def from_model_instance(cls, model: ModelType, instance: dal.BASE, operation_type: str) -> 'RecordMap':
        record_map = cls(model=model)
        model_operation_type = ModelOperationType.instantiate_enum(operation_type=operation_type)
        schema_class = record_map.parent_schema_class.value.return_schema(operation_type=model_operation_type)
        record_map.schema = schema_class.model_validate(instance)
        return record_map

    def __repr__(self) -> str:
        return f"<RecordMap(model={self.model.value.__name__}, data={self.data})>"
