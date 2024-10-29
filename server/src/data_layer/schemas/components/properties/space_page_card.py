from data_layer.schemas.components.properties.rich_text import RichTextObject
from pydantic import BaseModel, model_validator


class SpacePageCardProperties(BaseModel):
    pass

    class Config:
        extra = "forbid"
        from_attributes = True


class TitleProperty(SpacePageCardProperties):
    rich_text: RichTextObject

    @model_validator(mode="before")
    def set_title_constraints(cls, values):
        # values['rich_text']['annotations']['text_size'] = 32  # Fixed text size for Heading 1
        return values


class SpaceProperties(SpacePageCardProperties):
    title: TitleProperty


class PageProperties(SpacePageCardProperties):
    title: TitleProperty


class CardProperties(SpacePageCardProperties):
    title: TitleProperty
