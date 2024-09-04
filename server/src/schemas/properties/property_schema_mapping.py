from enum import Enum
from typing import Dict, Any
from pydantic import ValidationError
from block import (
    ParagraphBlockProperties,
    NumberedListBlockProperties,
    BulletedListBlockProperties,
    Heading1BlockProperties,
    Heading2BlockProperties,
    Heading3BlockProperties,
    EmbedLinkBlockProperties,
    FileBlockProperties,
)
from card_and_page import TitleProperty


class BlockMapping(Enum):
    ParagraphProperties = ParagraphBlockProperties
    NumberedListProperties = NumberedListBlockProperties
    BulletedListProperties = BulletedListBlockProperties
    Heading1Properties = Heading1BlockProperties
    Heading2Properties = Heading2BlockProperties
    Heading3Properties = Heading3BlockProperties
    EmbedLinkProperties = EmbedLinkBlockProperties
    FileProperties = FileBlockProperties

    @classmethod
    def instantiate_enum(cls, block_type: str) -> 'BlockMapping':
        if block_type.upper() == "PARAGRAPH":
            return cls.ParagraphProperties
        elif block_type.upper() == "NUMBERED_LIST":
            return cls.NumberedListProperties
        elif block_type.upper() == "BULLETED_LIST":
            return cls.BulletedListProperties
        elif block_type.upper() == "HEADING_1":
            return cls.Heading1Properties
        elif block_type.upper() == "HEADING_2":
            return cls.Heading2Properties
        elif block_type.upper() == "HEADING_3":
            return cls.Heading3Properties
        elif block_type.upper() == "EMBED_LINK":
            return cls.EmbedLinkProperties
        elif block_type.upper() == "FILE":
            return cls.FileProperties
        else:
            raise ValueError(f"'{block_type}' is not a valid block type.")

    def validate(self, properties: Dict[str, Any]) -> Dict[str, Any]:
        try:
            validated_properties = self.value(**properties)
            return validated_properties.dict()
        except ValidationError as e:
            raise ValueError(f"Invalid properties for the {self.value} pydantic block model: {str(e)}")


class PageCardMapping(Enum):
    TitleProperties = TitleProperty

    @classmethod
    def instantiate_enum(cls, component_type: str) -> 'PageCardMapping':
        if component_type.upper() == "CARD":
            return cls.TitleProperties
        elif component_type.upper() == "PAGE":
            return cls.TitleProperties
        else:
            raise ValueError(f"'{component_type}' isn't a valid component type.")

    def validate(self, properties: Dict[str, Any]) -> Dict[str, Any]:
        try:
            validated_properties = self.value(**properties)
            return validated_properties.dict()
        except ValidationError as e:
            raise ValueError(f"Invalid properties for the {self.value} pydantic block model: {str(e)}")