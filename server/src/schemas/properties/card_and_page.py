from rich_text import RichTextObject
from pydantic import BaseModel, model_validator
import pydantic
from typing import Optional, List, Dict, Union


class PageCardProperties(BaseModel):
    pass


class TitleProperty(PageCardProperties):
    rich_text: RichTextObject

    @model_validator(mode="before")
    def set_title_constraints(cls, values):
        # values['rich_text']['annotations']['text_size'] = 32  # Fixed text size for Heading 1
        # values['rich_text']['annotations']['bold'] = True  # Fixed bold for Heading 1
        # return values
        pass
