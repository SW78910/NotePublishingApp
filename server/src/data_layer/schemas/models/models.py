from typing import List, Optional, Dict, Any, Type
from pydantic import BaseModel, create_model, Field, model_validator
from data_layer.schemas.properties.block import BlockProperties
from data_layer.schemas.properties.card_and_page import TitleProperty
import uuid


class BaseModelSchema(BaseModel):
    pass

    class Config:
        from_attributes = True
        extra = "forbid"


class CreateBlockSchema(BaseModelSchema):
    uuid: str = str
    user_id: int
    properties: BlockProperties
    children: List[str]
    deleted: bool = False


class UpdateBlockSchema(BaseModelSchema):
    uuid: str
    properties: Optional[BlockProperties] = None
    children: Optional[List[str]] = None
    deleted: Optional[bool] = None

    @model_validator(mode='after')
    def check_fields_present(self) -> 'UpdateBlockSchema':
        if all(value is None for value in (self.properties, self.children, self.deleted)):
            raise ValueError("All values except uuid are None in UpdateBlockSchema.")
        return self


class GetBlockSchema(BaseModelSchema):
    uuid: str
    user_id: int
    properties: BlockProperties
    children: List[str]
    deleted: bool


class CreateCardSchema(BaseModelSchema):
    uuid: str = str
    user_id: int
    children: List[str]
    properties: TitleProperty
    width: int
    height: int
    x_position: int
    y_position: int
    sub_url: str
    deleted: bool = False


class UpdateCardSchema(BaseModel):
    uuid: str
    user_id: Optional[int] = None
    children: Optional[List[str]] = None
    properties: Optional[TitleProperty] = None
    width: Optional[int] = None
    height: Optional[int] = None
    x_position: Optional[int] = None
    y_position: Optional[int] = None
    sub_url: Optional[str] = None
    deleted: Optional[bool] = None

    @model_validator(mode='after')
    def check_fields_present(self) -> 'UpdateCardSchema':
        if all(value is None for field, value in self.__dict__.items() if field != 'uuid'):
            raise ValueError("All fields except uuid are None in UpdateCardSchema.")
        return self


class GetCardSchema(BaseModelSchema):
    uuid: str
    user_id: int
    children: List[str]
    properties: TitleProperty
    width: int
    height: int
    x_position: int
    y_position: int
    sub_url: str
    deleted: bool


class CreatePageSchema(BaseModelSchema):
    uuid: str = str
    user_id: int
    children: List[str]
    properties: TitleProperty
    sub_url: str
    deleted: bool = False


class UpdatePageSchema(BaseModel):
    uuid: str
    user_id: Optional[int] = None
    children: Optional[List[str]] = None
    properties: Optional[TitleProperty] = None
    sub_url: Optional[str] = None
    deleted: Optional[bool] = None

    @model_validator(mode='after')
    def check_fields_present(self) -> 'UpdatePageSchema':
        fields_to_check = ('user_id', 'children', 'properties', 'sub_url', 'deleted')
        if all(getattr(self, field) is None for field in fields_to_check):
            raise ValueError("All fields except uuid are None in UpdatePageSchema.")
        return self


class GetPageSchema(BaseModelSchema):
    uuid: str
    user_id: int
    children: List[str]
    properties: TitleProperty
    sub_url: str
    deleted: bool


class CreateSiteSchema(BaseModelSchema):
    uuid: str
    user_id: int
    user_id: int
    children: List[str]
    private_url: str = str(uuid.uuid4())
    public_url: str = str(uuid.uuid4())
    deleted: bool = False


class UpdateSiteSchema(BaseModel):
    uuid: str
    user_id: Optional[int] = None
    children: Optional[List[str]] = None
    private_url: Optional[str] = None
    public_url: Optional[str] = None
    deleted: Optional[bool] = None

    @model_validator(mode='after')
    def check_fields_present(self) -> 'UpdateSiteSchema':
        fields_to_check = ('user_id', 'children', 'private_url', 'public_url', 'deleted')
        if all(getattr(self, field) is None for field in fields_to_check):
            raise ValueError("All fields except uuid are None in UpdateSiteSchema.")
        return self


class GetSiteSchema(BaseModelSchema):
    uuid: str
    user_id: int
    user_id: int
    children: List[str]
    private_url: str
    public_url: str
    deleted: bool




