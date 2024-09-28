from typing import List, Optional
from pydantic import BaseModel, model_validator
from data_layer.schemas.components.properties.block import BlockProperties
from data_layer.schemas.components.properties.card_and_page import TitleProperty
from data_layer.schemas.components.properties.site_properties import SiteProperties


class BaseModelSchema(BaseModel):
    class Config:
        from_attributes = True
        extra = "forbid"


class CreateBlockSchema(BaseModelSchema):
    uuid: str
    user_id: int
    properties: BlockProperties
    children: List[str]
    deleted: bool = False


class UpdateBlockSchema(BaseModelSchema):
    uuid: str
    user_id: int
    properties: Optional[BlockProperties] = None
    children: Optional[List[str]] = None
    deleted: Optional[bool] = None

    @model_validator(mode='after')
    def check_fields_present(self) -> 'UpdateBlockSchema':
        if all(value is None for field, value in self.__dict__.items() if field not in {'uuid', 'user_id'}):
            raise ValueError("All fields except uuid are None in UpdateCardSchema.")
        return self


class GetBlockSchema(BaseModelSchema):
    uuid: str
    user_id: int
    properties: BlockProperties
    children: List[str]
    deleted: bool


class CreateCardSchema(BaseModelSchema):
    uuid: str
    user_id: int
    children: List[str]
    properties: TitleProperty
    width: int
    height: int
    x_position: int
    y_position: int
    sub_url: str
    deleted: bool = False

    # @model_validator(mode='after')
    # def set_sub_url(self) -> 'CreateCardSchema':
    #     if self.sub_url is not None:
    #         raise ValueError(f"Error - sub_url shouldn't be set when creating CardSchema for uuid - {self.uuid}")
    #     if self.properties.rich_text.text:
    #         self.sub_url = self.properties.rich_text.text.content
    #     else:
    #         raise ValueError(f"Error - title property should be set for CardSchema for uuid - {self.uuid}")
    #     return self


class UpdateCardSchema(BaseModel):
    uuid: str
    user_id: int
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
        if all(value is None for field, value in self.__dict__.items() if field not in {'uuid', 'user_id'}):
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
    uuid: str
    user_id: int
    children: List[str]
    properties: TitleProperty
    sub_url: str
    deleted: bool = False


class UpdatePageSchema(BaseModel):
    uuid: str
    user_id: int
    children: Optional[List[str]] = None
    properties: Optional[TitleProperty] = None
    sub_url: Optional[str] = None
    deleted: Optional[bool] = None

    @model_validator(mode='after')
    def check_fields_present(self) -> 'UpdatePageSchema':
        if all(value is None for field, value in self.__dict__.items() if field not in {'uuid', 'user_id'}):
            raise ValueError("All fields except uuid are None in UpdateCardSchema.")
        return self


class GetPageSchema(BaseModelSchema):
    uuid: str
    user_id: int
    children: List[str]
    properties: TitleProperty
    sub_url: str
    deleted: bool


class CreateSpaceSchema(BaseModelSchema):
    uuid: str
    user_id: int
    children: List[str]
    properties: TitleProperty
    sub_url: str
    deleted: bool = False


class UpdateSpaceSchema(BaseModel):
    uuid: str
    user_id: int
    children: Optional[List[str]] = None
    properties: Optional[TitleProperty] = None
    sub_url: Optional[str] = None
    deleted: Optional[bool] = None

    @model_validator(mode='after')
    def check_fields_present(self) -> 'UpdateSpaceSchema':
        if all(value is None for field, value in self.__dict__.items() if field not in {'uuid', 'user_id'}):
            raise ValueError("All fields except uuid are None in UpdateCardSchema.")
        return self


class GetSpaceSchema(BaseModelSchema):
    uuid: str
    user_id: int
    user_id: int
    children: List[str]
    properties: TitleProperty
    sub_url: str
    deleted: bool


class BaseModelSchema(BaseModel):
    class Config:
        from_attributes = True
        extra = "forbid"


class CreateSiteSchema(BaseModelSchema):
    uuid: str
    user_id: int
    children: List[str]
    private_url: str = str(uuid.uuid4())
    public_url: str = str(uuid.uuid4())
    properties: SiteProperties


class UpdateSiteSchema(BaseModel):
    uuid: str
    user_id: int
    children: Optional[List[str]] = None
    public_url: Optional[str] = None
    properties: Optional[SiteProperties] = None

    @model_validator(mode='after')
    def check_fields_present(self) -> 'UpdateSiteSchema':
        if all(value is None for field, value in self.__dict__.items() if field not in {'uuid', 'user_id'}):
            raise ValueError("All fields except uuid and user_id are None in UpdateSiteSchema.")
        return self


class GetSiteSchema(BaseModelSchema):
    uuid: str
    user_id: int
    children: List[str]
    private_url: str
    public_url: str
    properties: SiteProperties
