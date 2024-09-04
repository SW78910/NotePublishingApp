from rich_text import RichTextObject
from pydantic import BaseModel, model_validator
from datetime import datetime
from typing import Optional, List, Dict, Union


class BlockPropertyBase(BaseModel):
    class Config:
        extra = "forbid"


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
        # values['rich_text']['annotations']['bold'] = True  # Fixed bold for Heading 1
        # return values
        pass


class Heading2BlockProperties(HeadingBlockProperties):
    @model_validator(mode="before")
    def set_heading2_constraints(cls, values):
        pass


class Heading3BlockProperties(HeadingBlockProperties):
    @model_validator(mode="before")
    def set_heading3_constraints(cls, values):
        pass


class EmbedLinkBlockProperties(BlockPropertyBase):
    url: str = None


class InternalFileProperties(BlockPropertyBase):
    url: str
    expiry_time: datetime


class ExternalFileProperties(BlockPropertyBase):
    url: str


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


block_property_types = Union[
    "paragraph",
    "numbered_list",
    "bulleted_list",
    "heading_1",
    "heading_2",
    "heading_3",
    "embed_link",
    "file_block"
]

block_property_dicts = Union[
    ParagraphBlockProperties,
    NumberedListBlockProperties,
    BulletedListBlockProperties,
    Heading1BlockProperties,
    Heading2BlockProperties,
    Heading3BlockProperties,
    EmbedLinkBlockProperties,
    FileBlockProperties
]


class BlockProperties(BaseModel):
    type: block_property_types
    properties: block_property_dicts

    class Config:
        extra = "forbid"
