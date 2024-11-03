"""File defining the site properties. Note - the validators mean use model_validate when creating all these
schemas."""
from data_layer.schemas.components.properties.rich_text import RichTextObject
from pydantic import BaseModel, model_validator


class BaseProperties(BaseModel):
    """
    Base properties from which rest of file inherits.
    """
    pass

    class Config:
        extra = "forbid"
        from_attributes = True


class TitleProperty(BaseProperties):
    """
    Defines a title property.
    """
    rich_text: RichTextObject

    @model_validator(mode="before")
    def set_title_constraints(cls, values):
        # values['rich_text']['annotations']['text_size'] = 32  # Fixed text size for Heading 1
        return values


class BioProperty(BaseProperties):
    """
    Defines a bio property.
    """
    rich_text: RichTextObject


class SiteProperties(BaseProperties):
    """
    Defines site properties.
    """
    title: TitleProperty
    bio: BioProperty
