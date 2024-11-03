"""Defines enums and classes for mapping between model schema types. """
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
    """
    Here we define operation types.
    """
    GET = "GET"
    UPDATE = "UPDATE"
    CREATE = "CREATE"

    @classmethod
    def instantiate_enum(cls, operation_type: str) -> 'ModelOperationType':
        """
        Instantiates the enum.
        """
        if operation_type.upper() == "GET":
            return cls.GET
        elif operation_type.upper() == "UPDATE":
            return cls.UPDATE
        elif operation_type.upper() == "CREATE":
            return cls.CREATE
        else:
            raise ValueError(f"'{operation_type}' is not a valid model operation type.")


class SchemaTypesMixin(Enum):
    """
    This class is used to define schema types.
    """
    @classmethod
    def return_schema(cls, operation_type: ModelOperationType) -> Type[Schemas]:
        """
        This mixin is inherited by different model schema classes, and allows us to return the correct schema for
        a model when given the operation type.
        """
        if operation_type.value == "GET":
            return cls.GET
        elif operation_type.value == "UPDATE":
            return cls.UPDATE
        elif operation_type.value == "CREATE":
            return cls.CREATE


class BlockSchema(SchemaTypesMixin):
    """
    Defines the block schemas.
    """
    GET = GetBlockSchema
    UPDATE = UpdateBlockSchema
    CREATE = CreateBlockSchema


class CardSchema(SchemaTypesMixin):
    """
    Defines the card schemas.
    """
    GET = GetCardSchema
    UPDATE = UpdateCardSchema
    CREATE = CreateCardSchema


class PageSchema(SchemaTypesMixin):
    """
    Defines the page schemas.
    """
    GET = GetPageSchema
    UPDATE = UpdatePageSchema
    CREATE = CreatePageSchema


class SpaceSchema(SchemaTypesMixin):
    """
    Defines the space schemas.
    """
    GET = GetSpaceSchema
    UPDATE = UpdateSpaceSchema
    CREATE = CreateSpaceSchema


class SiteSchema(SchemaTypesMixin):
    """
    Defines the site schemas.
    """
    GET = GetSiteSchema
    UPDATE = UpdateSiteSchema
    CREATE = CreateSiteSchema


class ModelSchemaMapping(Enum):
    """
    Enum that allows us to hold all schema types, and map a string to the correct schema map.
    """
    BlockSchemaMap = BlockSchema
    CardSchemaMap = CardSchema
    PageSchemaMap = PageSchema
    SpaceSchemaMap = SpaceSchema
    SiteSchemaMap = SiteSchema

    @classmethod
    def instantiate_enum(cls, model_type: str) -> 'ModelSchemaMapping':
        """
        Instantiates the enum.
        """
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
