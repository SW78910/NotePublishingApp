from typing import List, Optional, Dict
from pydantic import BaseModel, Field, model_validator
from schemas.properties.block import BlockProperties
from schemas.properties.card_and_page import PageCardProperties
from schemas.properties.property_schema_mapping import BlockMapping, PageCardMapping


class BaseModelSchema(BaseModel):
    pass

    class Config:
        orm_mode = True
        extra = "forbid"

    @classmethod
    def strict(cls):
        """Strict schema for record creation"""
        return cls


class BlockSchema(BaseModelSchema):
    uuid: str
    parent: str
    properties: BlockProperties
    children: List[str]
    deleted: Optional[bool] = False

    @model_validator(mode="before")
    def validate_properties_field(cls, values):
        properties = values.get('properties')
        block_type = properties.get("type")
        properties = properties.get("properties")

        if not block_type or not properties:
            raise ValueError('Both `type` and `properties` must be provided.')

        try:
            block_schema = BlockMapping.instantiate_enum(block_type)
            validated_properties = block_schema.validate(properties)
            values['properties'] = validated_properties
        except ValueError as e:
            raise ValueError(f"Validation error for block type '{block_type}': {str(e)}")

        return values


class CardSchema(BaseModelSchema):
    id: int
    uuid: str
    parent: str
    children: List[str]
    properties: PageCardProperties
    width: int
    height: int
    x_position: int
    y_position: int
    sub_url: str
    deleted: Optional[bool] = False

    @model_validator(mode="before")
    def validate_properties_field(cls, values):
        properties = values.get('properties')

        try:
            block_schema = PageCardMapping.instantiate_enum("card")
            validated_properties = block_schema.validate(properties)
            values['properties'] = validated_properties
        except ValueError as e:
            raise ValueError(f"Validation error for card property: {str(e)}")

        return values


class PageSchema(BaseModelSchema):
    id: int
    uuid: str
    parent: str
    children: List[str]
    properties: PageCardProperties
    sub_url: str
    deleted: Optional[bool] = False

    @model_validator(mode="before")
    def validate_properties_field(cls, values):
        properties = values.get('properties')

        try:
            block_schema = PageCardMapping.instantiate_enum("page")
            validated_properties = block_schema.validate(properties)
            values['properties'] = validated_properties
        except ValueError as e:
            raise ValueError(f"Validation error for page property: {str(e)}")

        return values


class SiteSchema(BaseModelSchema):
    id: int
    uuid: str
    user_id: str
    children: List[str]
    private_url: str
    public_url: str
    deleted: Optional[bool] = False




