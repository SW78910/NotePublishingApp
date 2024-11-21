"""Defines properties for pages. Note - the validators mean use model_validate when creating all these schemas."""
from data_layer.schemas.components.properties.rich_text import RichTextObject
from pydantic import BaseModel, model_validator


class PagePropertyBaseModel(BaseModel):
    """
    Base model from which rest of file inherits.
    """
    pass

    class Config:
        extra = "forbid"
        from_attributes = True


class TitleProperty(PagePropertyBaseModel):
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


class PageProperties(PagePropertyBaseModel):
    """
    Defines page properties.
    """
    title: TitleProperty
