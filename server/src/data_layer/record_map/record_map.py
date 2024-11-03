"""Defines the RecordMap object. """
from typing import Dict, Any, Optional
from data_layer.models.helper_functions.components.core_models.model_mapping import ModelType
from data_layer.schemas.components.models.model_schema_mapping import ModelSchemaMapping, ModelOperationType, Schemas, \
    CreateSchemas, UpdateSchemas, GetSchemas
from data_layer.database import dal


class RecordMap:
    """
    This class defines the RecordMap object - which is a universal object which holds the schemas representing
    all the component model types (Site, Space, Page, Card, Block). We read and write to the database through
    the RecordMap object.
    """

    def __init__(self, model: ModelType):
        """
        The constructor for the RecordMap class.
        """
        self.model: ModelType = model
        self.schema_class: ModelSchemaMapping = ModelSchemaMapping.instantiate_enum(model_type=self.model.to_str())
        self.schema: Optional[Schemas] = None

    # def populate_from_dict(self, data: Dict[str, Any], operation_type: str) -> None:
    #     model_operation_type = ModelOperationType.instantiate_enum(operation_type=operation_type)
    #     schema_class = self.schema_class.value.return_schema(operation_type=model_operation_type)
    #     self.schema = schema_class.model_validate(data)

    def populate_from_schema(self, schema: Schemas, operation_type: str) -> None:
        """
        Allows us to populate the schema of a record map. We perform checks to ensure the class of the schema we're
        adding is correct for that given RecordMap's model.
        """
        model_operation_type = ModelOperationType.instantiate_enum(operation_type=operation_type)
        schema_class = self.schema_class.value.return_schema(operation_type=model_operation_type)
        if schema_class.value == type(schema):
            self.schema = schema
        else:
            raise ValueError(f"Rmap schema class - {schema_class.value} doesn't match incoming "
                             f"schema class - {type(schema)}")

    def check_schema_presence(self, schema_type: str) -> None:
        """
        This method checks that the schema on our record map is of the correct type (e.g. a get, create, update schema).
        """
        if self.schema is None:
            raise ValueError("self.schema is None - must have a schema in the RecordMap.")

        model_operation_type = ModelOperationType.instantiate_enum(operation_type=schema_type)

        schema_types = {
            "UPDATE": UpdateSchemas,
            "GET": GetSchemas,
            "CREATE": CreateSchemas
        }

        expected_schema_type = schema_types.get(model_operation_type.value)
        if not any(isinstance(self.schema, t) for t in expected_schema_type.__args__):
            raise ValueError(f"RecordMap schema isn't of the {schema_type.lower()} schema type.")

    @classmethod
    def from_model_instance(cls, model: ModelType, instance: dal.BASE, operation_type: str) -> 'RecordMap':
        """
        This method creates the appropriate RecordMap object from a model instance.
        """
        record_map = cls(model=model)
        model_operation_type = ModelOperationType.instantiate_enum(operation_type=operation_type)
        schema_class = record_map.schema_class.value.return_schema(operation_type=model_operation_type)
        record_map.schema = schema_class.value.model_validate(instance)
        return record_map

