from data_layer.schemas.properties.rich_text import RichTextObject
from pydantic import BaseModel, model_validator


class PageCardProperties(BaseModel):
    pass

    class Config:
        extra = "forbid"


class TitleProperty(PageCardProperties):
    rich_text: RichTextObject

    @model_validator(mode="before")
    def set_title_constraints(cls, values):
        # values['rich_text']['annotations']['text_size'] = 32  # Fixed text size for Heading 1
        return values
