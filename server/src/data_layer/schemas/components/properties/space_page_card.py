"""Defines properties for spaces, pages and cards. Note - the validators mean use model_validate when creating all these
schemas."""
from data_layer.schemas.components.properties.rich_text import RichTextObject
from pydantic import BaseModel, model_validator


class SpacePageCardProperties(BaseModel):
    """
    Base model from which rest of file inherits.
    """
    pass

    class Config:
        extra = "forbid"
        from_attributes = True


class TitleProperty(SpacePageCardProperties):
    """
    Defines the title property.
    """
    rich_text: RichTextObject

    @model_validator(mode="before")
    def set_title_constraints(cls, values):
        """
        Validator for title property.
        """
        # values['rich_text']['annotations']['text_size'] = 32  # Fixed text size for Heading 1
        return values


class SpaceProperties(SpacePageCardProperties):
    """
    Defines space properties.
    """
    title: TitleProperty


class PageProperties(SpacePageCardProperties):
    """
    Defines page properties.
    """
    title: TitleProperty


class CardProperties(SpacePageCardProperties):
    """
    Defines card properties.
    """
    title: TitleProperty
