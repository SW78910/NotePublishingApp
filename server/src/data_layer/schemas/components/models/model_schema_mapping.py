from enum import Enum
from typing import Union, Type
from data_layer.schemas.components.models.models import (
    GetBlockSchema,
    UpdateBlockSchema,
    CreateBlockSchema,
    GetCardSchema,
    UpdateCardSchema,
    CreateCardSchema,
    GetPageSchema,
    UpdatePageSchema,
    CreatePageSchema,
    GetSpaceSchema,
    UpdateSpaceSchema,
    CreateSpaceSchema
)


Schemas = Union[GetBlockSchema, UpdateBlockSchema, CreateBlockSchema,
                GetCardSchema, UpdateCardSchema, CreateCardSchema,
                GetPageSchema, UpdatePageSchema, CreatePageSchema,
                GetSpaceSchema, UpdateSpaceSchema, CreateSpaceSchema]

UpdateSchemas = Union[UpdateBlockSchema, UpdateCardSchema, UpdatePageSchema, UpdateSpaceSchema]
GetSchemas = Union[GetBlockSchema, GetCardSchema, GetPageSchema, GetSpaceSchema]
CreateSchemas = Union[CreateBlockSchema, CreateCardSchema, CreatePageSchema, CreateSpaceSchema]


class ModelOperationType(Enum):
    GET = "GET"
    UPDATE = "UPDATE"
    CREATE = "CREATE"

    @classmethod
    def instantiate_enum(cls, operation_type: str) -> 'ModelOperationType':
        if operation_type.upper() == "GET":
            return cls.GET
        elif operation_type.upper() == "UPDATE":
            return cls.UPDATE
        elif operation_type.upper() == "CREATE":
            return cls.CREATE
        else:
            raise ValueError(f"'{operation_type}' is not a valid model operation type.")


class SchemaTypesMixin(Enum):
    def return_schema(self, operation_type: ModelOperationType) -> Type[Schemas]:
        if operation_type.value == "GET":
            return self.GET
        elif operation_type.value == "UPDATE":
            return self.UPDATE
        elif operation_type.value == "CREATE":
            return self.CREATE


class BlockSchema(SchemaTypesMixin):
    GET = GetBlockSchema
    UPDATE = UpdateBlockSchema
    CREATE = CreateBlockSchema


class CardSchema(SchemaTypesMixin):
    GET = GetCardSchema
    UPDATE = UpdateCardSchema
    CREATE = CreateCardSchema


class PageSchema(SchemaTypesMixin):
    GET = GetPageSchema
    UPDATE = UpdatePageSchema
    CREATE = CreatePageSchema


class SpaceSchema(SchemaTypesMixin):
    GET = GetSpaceSchema
    UPDATE = UpdateSpaceSchema
    CREATE = CreateSpaceSchema


class ModelSchemaMapping(Enum):
    BlockSchemaMap = BlockSchema
    CardSchemaMap = CardSchema
    PageSchemaMap = PageSchema
    SpaceSchemaMap = SpaceSchema

    @classmethod
    def instantiate_enum(cls, model_type: str) -> 'ModelSchemaMapping':
        if model_type.upper() == "BLOCK":
            return cls.BlockSchemaMap
        elif model_type.upper() == "CARD":
            return cls.CardSchemaMap
        elif model_type.upper() == "PAGE":
            return cls.PageSchemaMap
        elif model_type.upper() == "SITE":
            return cls.SpaceSchemaMap
        else:
            raise ValueError(f"'{model_type}' is not a valid model type.")
