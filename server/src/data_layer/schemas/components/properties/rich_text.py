"""File containing the rich text object. Note - the validators mean use model_validate when creating all these
schemas."""
from pydantic import BaseModel, Field, conint, AnyUrl
from typing import Optional, List, Dict, Union
from enum import Enum


class RichTextTypeEnum(Enum):
    """
    Enum representing the rich text type.
    """
    TEXT_TYPE = "text"


class BaseProperties(BaseModel):
    """
    Base properties from which rich text inherits.
    """
    class Config:
        extra = "forbid"
        from_attributes = True
        use_enum_values = True


class Text(BaseProperties):
    """
    Represents the text part of rich text.
    """
    content: str
    link: Optional[AnyUrl] = None


class Annotations(BaseProperties):
    """
    Represents the annotations part of rich text.
    """
    bold: bool
    italics: bool
    underline: bool
    text_size: conint(gt=8)


class RichTextObject(BaseProperties):
    """
    Represents a rich text object.
    """
    rich_text_type: RichTextTypeEnum
    text: Text
    annotations: Annotations
    # plain_text: str
