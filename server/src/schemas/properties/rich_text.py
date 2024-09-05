from pydantic import BaseModel, Field, conint, AnyUrl
from typing import Optional, List, Dict, Union
from enum import Enum


class RichTextTypeEnum(Enum):
    TEXT_TYPE = "text"


class Text(BaseModel):
    content: str
    link: Optional[AnyUrl] = None


class Annotations(BaseModel):
    bold: bool
    italics: bool
    underline: bool
    text_size: conint(gt=8)


class RichTextObject(BaseModel):
    rich_text_type: RichTextTypeEnum
    text: Text
    annotations: Annotations
    # plain_text: str
