from enum import Enum
from typing import Dict, Any, Union, Type
from pydantic import ValidationError, BaseModel
from data_layer.schemas.models.models import (
    GetBlockSchema,
    UpdateBlockSchema,
    CreateBlockSchema,
    GetCardSchema,
    UpdateCardSchema,
    CreateCardSchema,
    GetPageSchema,
    UpdatePageSchema,
    CreatePageSchema,
    GetSiteSchema,
    UpdateSiteSchema,
    CreateSiteSchema
)


Schemas = Union[GetBlockSchema, UpdateBlockSchema, CreateBlockSchema,
                GetCardSchema, UpdateCardSchema, CreateCardSchema,
                GetPageSchema, UpdatePageSchema, CreatePageSchema,
                GetSiteSchema, UpdateSiteSchema, CreateSiteSchema]

UpdateSchemas = Union[UpdateBlockSchema, UpdateCardSchema, UpdatePageSchema, UpdateSiteSchema]
GetSchemas = Union[GetBlockSchema, GetCardSchema, GetPageSchema, GetSiteSchema]
CreateSchemas = Union[CreateBlockSchema, CreateCardSchema, CreatePageSchema, CreateSiteSchema]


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


class SiteSchema(SchemaTypesMixin):
    GET = GetSiteSchema
    UPDATE = UpdateSiteSchema
    CREATE = CreateSiteSchema


class ModelSchemaMapping(Enum):
    BlockSchemaMap = BlockSchema
    CardSchemaMap = CardSchema
    PageSchemaMap = PageSchema
    SiteSchemaMap = SiteSchema

    @classmethod
    def instantiate_enum(cls, model_type: str) -> 'ModelSchemaMapping':
        if model_type.upper() == "BLOCK":
            return cls.BlockSchemaMap
        elif model_type.upper() == "CARD":
            return cls.CardSchemaMap
        elif model_type.upper() == "PAGE":
            return cls.PageSchemaMap
        elif model_type.upper() == "SITE":
            return cls.SiteSchemaMap
        else:
            raise ValueError(f"'{model_type}' is not a valid model type.")
