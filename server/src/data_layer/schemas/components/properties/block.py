from data_layer.schemas.components.properties.rich_text import RichTextObject
from pydantic import BaseModel, model_validator, AnyUrl, ValidationError
from datetime import datetime
from typing import Optional, Union
from enum import Enum


class BlockPropertyBase(BaseModel):
    class Config:
        extra = "forbid"
        from_attributes = True


class ParagraphBlockProperties(BlockPropertyBase):
    rich_text: RichTextObject


class NumberedListBlockProperties(BlockPropertyBase):
    rich_text: RichTextObject


class BulletedListBlockProperties(BlockPropertyBase):
    rich_text: RichTextObject


class HeadingBlockProperties(BlockPropertyBase):
    rich_text: RichTextObject


class Heading1BlockProperties(HeadingBlockProperties):
    @model_validator(mode="before")
    def set_heading1_constraints(cls, values):
        # values['rich_text']['annotations']['text_size'] = 32  # Fixed text size for Heading 1
        return values


class Heading2BlockProperties(HeadingBlockProperties):
    @model_validator(mode="before")
    def set_heading2_constraints(cls, values):
        return values


class Heading3BlockProperties(HeadingBlockProperties):
    @model_validator(mode="before")
    def set_heading3_constraints(cls, values):
        return values


class EmbedLinkBlockProperties(BlockPropertyBase):
    url: AnyUrl


class InternalFileProperties(BlockPropertyBase):
    url: AnyUrl
    expiry_time: datetime


class ExternalFileProperties(BlockPropertyBase):
    url: AnyUrl


class FileBlockProperties(BlockPropertyBase):
    type: str  # Can be "internal" or "external"
    internal: Optional[InternalFileProperties] = None
    external: Optional[ExternalFileProperties] = None
    name: str

    @model_validator(mode="before")
    def check_type_consistency(cls, values):
        file_type = values.get('type')
        internal = values.get('internal')
        external = values.get('external')

        if file_type == 'internal':
            if not internal:
                raise ValueError('For type "internal", internal field must be provided.')
            if external:
                raise ValueError('For type "internal", external field must not be provided.')
        elif file_type == 'external':
            if not external:
                raise ValueError('For type "external", external field must be provided.')
            if internal:
                raise ValueError('For type "external", internal field must not be provided.')
        else:
            raise ValueError('The type field must be either "internal" or "external".')

        return values


# Define an Enum for the block types
class BlockTypeEnum(Enum):
    paragraph = "paragraph"
    numbered_list = "numbered_list"
    bulleted_list = "bulleted_list"
    heading_1 = "heading_1"
    heading_2 = "heading_2"
    heading_3 = "heading_3"
    embed_link = "embed_link"
    file_block = "file_block"


class BlockProperties(BaseModel):
    type: BlockTypeEnum
    properties: Union[
        ParagraphBlockProperties,
        NumberedListBlockProperties,
        BulletedListBlockProperties,
        Heading1BlockProperties,
        Heading2BlockProperties,
        Heading3BlockProperties,
        EmbedLinkBlockProperties,
        FileBlockProperties
    ]

    class Config:
        extra = "forbid"
        from_attributes = True

    @model_validator(mode="before")
    def validate_properties(cls, values):
        block_type = values.get('type')
        properties = values.get('properties')

        if not block_type or not properties:
            raise ValueError("Both 'type' and 'properties' must be provided.")

        property_class = cls.get_property_class(block_type)
        try:
            validated_properties = property_class(**properties)
            values['properties'] = validated_properties.model_dump()
        except ValidationError as e:
            raise ValueError(f"Invalid properties for {block_type}: {str(e)}")

        return values

    @staticmethod
    def get_property_class(block_type: BlockTypeEnum):
        mapping = {
            BlockTypeEnum.paragraph.value: ParagraphBlockProperties,
            BlockTypeEnum.numbered_list.value: NumberedListBlockProperties,
            BlockTypeEnum.bulleted_list.value: BulletedListBlockProperties,
            BlockTypeEnum.heading_1.value: Heading1BlockProperties,
            BlockTypeEnum.heading_2.value: Heading2BlockProperties,
            BlockTypeEnum.heading_3.value: Heading3BlockProperties,
            BlockTypeEnum.embed_link.value: EmbedLinkBlockProperties,
            BlockTypeEnum.file_block.value: FileBlockProperties,
        }
        if block_type not in mapping:
            raise ValueError(f"Invalid block type: {block_type} when creating properties.")

        return mapping.get(block_type)
