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
    CreateSpaceSchema,
    GetSiteSchema,
    UpdateSiteSchema,
    CreateSiteSchema
)


Schemas = Union[GetBlockSchema, UpdateBlockSchema, CreateBlockSchema,
                GetCardSchema, UpdateCardSchema, CreateCardSchema,
                GetPageSchema, UpdatePageSchema, CreatePageSchema,
                GetSpaceSchema, UpdateSpaceSchema, CreateSpaceSchema,
                GetSiteSchema, UpdateSiteSchema, CreateSiteSchema]

UpdateSchemas = Union[UpdateBlockSchema, UpdateCardSchema, UpdatePageSchema, UpdateSpaceSchema, UpdateSiteSchema]
GetSchemas = Union[GetBlockSchema, GetCardSchema, GetPageSchema, GetSpaceSchema, GetSiteSchema]
CreateSchemas = Union[CreateBlockSchema, CreateCardSchema, CreatePageSchema, CreateSpaceSchema, CreateSiteSchema]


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
    @classmethod
    def return_schema(cls, operation_type: ModelOperationType) -> Type[Schemas]:
        if operation_type.value == "GET":
            return cls.GET
        elif operation_type.value == "UPDATE":
            return cls.UPDATE
        elif operation_type.value == "CREATE":
            return cls.CREATE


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


class SiteSchema(SchemaTypesMixin):
    GET = GetSiteSchema
    UPDATE = UpdateSiteSchema
    CREATE = CreateSiteSchema


class ModelSchemaMapping(Enum):
    BlockSchemaMap = BlockSchema
    CardSchemaMap = CardSchema
    PageSchemaMap = PageSchema
    SpaceSchemaMap = SpaceSchema
    SiteSchemaMap = SiteSchema

    @classmethod
    def instantiate_enum(cls, model_type: str) -> 'ModelSchemaMapping':
        if model_type.upper() == "BLOCK":
            return cls.BlockSchemaMap
        elif model_type.upper() == "CARD":
            return cls.CardSchemaMap
        elif model_type.upper() == "PAGE":
            return cls.PageSchemaMap
        elif model_type.upper() == "SPACE":
            return cls.SpaceSchemaMap
        elif model_type.upper() == "SITE":
            return cls.SiteSchemaMap
        else:
            raise ValueError(f"'{model_type}' is not a valid model type.")
