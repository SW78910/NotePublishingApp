from typing import List, Optional, Dict, Any, Type
from pydantic import BaseModel, create_model, Field
from schemas.properties.block import BlockProperties
from schemas.properties.card_and_page import TitleProperty


class BaseModelSchema(BaseModel):
    pass

    class Config:
        extra = "forbid"

    @classmethod
    def create_partial_schema(cls, model_data: Dict[str, Any]) -> type[BaseModel]:
        """
        Creates a new Pydantic model with all fields from the original model
        that are present in the incoming model data.
        """
        fields = []
        for name, field in cls.model_fields.items():
            if name in model_data:
                fields.append((name, field))

        kwargs = {}
        for name, field_info in fields:
            kwargs[name] = (field_info.annotation, field_info)

        return create_model('PartialSchema', **kwargs)


class BlockSchema(BaseModelSchema):
    uuid: str
    parent: str
    properties: BlockProperties
    children: List[str]
    deleted: Optional[bool] = False


class CardSchema(BaseModelSchema):
    id: int
    uuid: str
    parent: str
    children: List[str]
    properties: TitleProperty
    width: int
    height: int
    x_position: int
    y_position: int
    sub_url: str
    deleted: Optional[bool] = False


class PageSchema(BaseModelSchema):
    id: int
    uuid: str
    parent: str
    children: List[str]
    properties: TitleProperty
    sub_url: str
    deleted: Optional[bool] = False


class SiteSchema(BaseModelSchema):
    id: int
    uuid: str
    user_id: str
    children: List[str]
    private_url: str
    public_url: str
    deleted: Optional[bool] = False
