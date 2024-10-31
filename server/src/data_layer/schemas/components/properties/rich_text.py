from pydantic import BaseModel, Field, conint, AnyUrl
from typing import Optional, List, Dict, Union
from enum import Enum


class RichTextTypeEnum(Enum):
    TEXT_TYPE = "text"


class BaseProperties(BaseModel):
    class Config:
        extra = "forbid"
        from_attributes = True
        use_enum_values = True


class Text(BaseProperties):
    content: str
    link: Optional[AnyUrl] = None


class Annotations(BaseProperties):
    bold: bool
    italics: bool
    underline: bool
    text_size: conint(gt=8)


class RichTextObject(BaseProperties):
    rich_text_type: RichTextTypeEnum
    text: Text
    annotations: Annotations
    # plain_text: str
