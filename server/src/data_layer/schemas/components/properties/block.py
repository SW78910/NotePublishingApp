"""This file contains the schemas for blocks. Note - the validators mean use model_validate when creating all these
schemas."""
from data_layer.schemas.components.properties.rich_text import RichTextObject
from pydantic import BaseModel, model_validator, AnyUrl, ValidationError
from datetime import datetime
from typing import Optional, Union
from enum import Enum


class BlockPropertyBase(BaseModel):
    """
    Base schema from which other schemas inherit.
    """
    class Config:
        extra = "forbid"
        from_attributes = True


class ParagraphBlockProperties(BlockPropertyBase):
    """
    Defines the schema for a paragraph block object.
    """
    rich_text: RichTextObject


class NumberedListBlockProperties(BlockPropertyBase):
    """
    Defines the schema for a numbered list block object.
    """
    rich_text: RichTextObject


class BulletedListBlockProperties(BlockPropertyBase):
    """
    Defines the schema for a bulleted list block object.
    """
    rich_text: RichTextObject


class HeadingBlockProperties(BlockPropertyBase):
    """
    Defines the schema for a heading block object.
    """
    rich_text: RichTextObject


class Heading1BlockProperties(HeadingBlockProperties):
    """
    Defines the schema for a heading 1 block object.
    """
    @model_validator(mode="before")
    def set_heading1_constraints(cls, values):
        """
        Validator on the object.
        """
        # values['rich_text']['annotations']['text_size'] = 32  # Fixed text size for Heading 1
        return values


class Heading2BlockProperties(HeadingBlockProperties):
    """
    Defines the schema for a heading 2 block object.
    """
    @model_validator(mode="before")
    def set_heading2_constraints(cls, values):
        """
        Validator on the object.
        """
        return values


class Heading3BlockProperties(HeadingBlockProperties):
    """
    Defines the schema on the heading 3 block object.
    """
    @model_validator(mode="before")
    def set_heading3_constraints(cls, values):
        """
        Validator on the object.
        """
        return values


class EmbedLinkBlockProperties(BlockPropertyBase):
    """
    Schema representing embedded links.
    """
    url: AnyUrl


class InternalFileProperties(BlockPropertyBase):
    """
    Schema representing internally held files.
    """
    url: AnyUrl
    expiry_time: datetime


class ExternalFileProperties(BlockPropertyBase):
    """
    Schema representing externally held files on a URL.
    """
    url: AnyUrl


class FileBlockProperties(BlockPropertyBase):
    """
    Schema representing files.
    """
    type: str  # Can be "internal" or "external"
    internal: Optional[InternalFileProperties] = None
    external: Optional[ExternalFileProperties] = None
    name: str

    @model_validator(mode="before")
    def check_type_consistency(cls, values):
        """
        Validator on the object.
        """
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
    """
    Enum holding all block types.
    """
    paragraph = "paragraph"
    numbered_list = "numbered_list"
    bulleted_list = "bulleted_list"
    heading_1 = "heading_1"
    heading_2 = "heading_2"
    heading_3 = "heading_3"
    embed_link = "embed_link"
    file_block = "file_block"


class BlockProperties(BlockPropertyBase):
    """
    Schema representing block properties.
    """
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

    @model_validator(mode="before")
    def validate_properties(cls, values):
        """
        Validator for the object.
        """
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
        """
        Gets the correct schema when given a block properties type.
        """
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
