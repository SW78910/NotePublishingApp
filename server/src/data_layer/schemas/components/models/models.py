from typing import List, Optional
from pydantic import BaseModel, model_validator, Field
from data_layer.schemas.components.properties.block import BlockProperties
from data_layer.schemas.components.properties.space_page_card import SpaceProperties, PageProperties, CardProperties
from data_layer.schemas.components.properties.site_properties import SiteProperties
from datetime import datetime
import uuid


class BaseModelSchema(BaseModel):
    class Config:
        from_attributes = True
        extra = "forbid"


class CreateBlockSchema(BaseModelSchema):
    uuid: str
    user_id: int
    properties: BlockProperties
    parent_block_uuid: Optional[str] = None
    parent_card_uuid: Optional[str] = None
    children: List[str] = Field(default_factory=lambda: [])
    deleted: bool = False
    deleted_at: Optional[datetime] = None
    deleted_by_parent: bool = False

    @model_validator(mode='after')
    def validate_fields(self) -> 'CreateBlockSchema':
        if len(self.children) > 0:
            raise ValueError("Length of children can't be greater than 0 when creating an object.")

        if self.parent_block_uuid is None and self.parent_card_uuid is None:
            raise ValueError("Both parent block uuid and card uuid are None in CreateBlockSchema.")
        elif self.parent_block_uuid and self.parent_card_uuid:
            raise ValueError("Both parent block uuid and card uuid are present in CreateBlockSchema.")

        if self.deleted is True:
            raise ValueError("deleted can't be true when creating block.")
        elif self.deleted_at is not None:
            raise ValueError("deleted_at can't be present when creating block.")
        elif self.deleted_by_parent is True:
            raise ValueError("deleted_by_parent can't be true when creating block.")

        return self


class UpdateBlockSchema(BaseModelSchema):
    uuid: str
    user_id: int
    properties: Optional[BlockProperties] = None
    parent_block_uuid: Optional[str] = None
    parent_card_uuid: Optional[str] = None
    children: Optional[List[str]] = None
    deleted: Optional[bool] = None
    deleted_at: Optional[datetime] = None
    deleted_by_parent: Optional[bool] = None

    @model_validator(mode='after')
    def check_fields_present(self) -> 'UpdateBlockSchema':
        if all(value is None for field, value in self.__dict__.items() if field not in {'uuid', 'user_id'}):
            raise ValueError("All fields except uuid are None in UpdateCardSchema.")

        if self.parent_block_uuid and self.parent_card_uuid:
            if self.parent_block_uuid is None and self.parent_card_uuid is None:
                raise ValueError("Both parent block uuid and card uuid are None in UpdateBlockSchema.")
            elif self.parent_block_uuid and self.parent_card_uuid:
                raise ValueError("Both parent block uuid and card uuid are present in UpdateBlockSchema.")

        if self.deleted is False:
            if self.deleted_at is not None:
                raise ValueError("deleted_at can't be present when updating block to be not deleted.")
            elif self.deleted_by_parent is True:
                raise ValueError("deleted_by_parent can't be true when updating block to be not deleted.")
        elif self.deleted is True:
            if self.deleted_at is None:
                raise ValueError("deleted_at must be present when updating block to be deleted.")

        return self


class GetBlockSchema(BaseModelSchema):
    uuid: str
    user_id: int
    properties: BlockProperties
    parent_block_uuid: Optional[str]
    parent_card_uuid: Optional[str]
    children: List[str]
    deleted: bool
    deleted_at: Optional[datetime]
    deleted_by_parent: bool


class CreateCardSchema(BaseModelSchema):
    uuid: str
    user_id: int
    parent_uuid: str
    children: List[str] = Field(default_factory=lambda: [])
    properties: CardProperties
    width: int
    height: int
    x_position: int
    y_position: int
    deleted: bool = False
    deleted_at: Optional[datetime] = None
    deleted_by_parent: bool = False

    @model_validator(mode='after')
    def validate_fields(self) -> 'CreateCardSchema':
        if len(self.children) > 0:
            raise ValueError("Length of children can't be greater than 0 when creating an object.")
        if self.deleted is True:
            raise ValueError("deleted can't be true when creating card.")
        elif self.deleted_at is not None:
            raise ValueError("deleted_at can't be present when creating card.")
        elif self.deleted_by_parent is True:
            raise ValueError("deleted_by_parent can't be true when creating card.")

        return self


class UpdateCardSchema(BaseModelSchema):
    uuid: str
    user_id: int
    parent_uuid: Optional[str] = None
    children: Optional[List[str]] = None
    properties: Optional[CardProperties] = None
    width: Optional[int] = None
    height: Optional[int] = None
    x_position: Optional[int] = None
    y_position: Optional[int] = None
    deleted: Optional[bool] = None
    deleted_at: Optional[datetime] = None
    deleted_by_parent: Optional[bool] = None

    @model_validator(mode='after')
    def check_fields_present(self) -> 'UpdateCardSchema':
        if all(value is None for field, value in self.__dict__.items() if field not in {'uuid', 'user_id'}):
            raise ValueError("All fields except uuid are None in UpdateCardSchema.")

        if self.deleted is False:
            if self.deleted_at is not None:
                raise ValueError("deleted_at can't be present when updating card to be not deleted.")
            elif self.deleted_by_parent is True:
                raise ValueError("deleted_by_parent can't be true when updating card to be not deleted.")
        elif self.deleted is True:
            if self.deleted_at is None:
                raise ValueError("deleted_at must be present when updating card to be deleted.")

        return self


class GetCardSchema(BaseModelSchema):
    uuid: str
    user_id: int
    parent_uuid: str
    children: List[str]
    properties: CardProperties
    width: int
    height: int
    x_position: int
    y_position: int
    deleted: bool
    deleted_at: Optional[datetime]
    deleted_by_parent: bool


class CreatePageSchema(BaseModelSchema):
    uuid: str
    user_id: int
    parent_uuid: str
    children: List[str] = Field(default_factory=lambda: [])
    properties: PageProperties
    deleted: bool = False
    deleted_at: Optional[datetime] = None
    deleted_by_parent: bool = False

    @model_validator(mode='after')
    def validate_fields(self) -> 'CreatePageSchema':
        if len(self.children) > 0:
            raise ValueError("Length of children can't be greater than 0 when creating an object.")
        if self.deleted is True:
            raise ValueError("deleted can't be true when creating page.")
        elif self.deleted_at is not None:
            raise ValueError("deleted_at can't be present when creating page.")
        elif self.deleted_by_parent is True:
            raise ValueError("deleted_by_parent can't be true when creating page.")

        return self


class UpdatePageSchema(BaseModelSchema):
    uuid: str
    user_id: int
    parent_uuid: Optional[str] = None
    children: Optional[List[str]] = None
    properties: Optional[PageProperties] = None
    deleted: Optional[bool] = None
    deleted_at: Optional[datetime] = None
    deleted_by_parent: Optional[bool] = None

    @model_validator(mode='after')
    def check_fields_present(self) -> 'UpdatePageSchema':
        if all(value is None for field, value in self.__dict__.items() if field not in {'uuid', 'user_id'}):
            raise ValueError("All fields except uuid are None in UpdateCardSchema.")

        if self.deleted is False:
            if self.deleted_at is not None:
                raise ValueError("deleted_at can't be present when updating page to be not deleted.")
            elif self.deleted_by_parent is True:
                raise ValueError("deleted_by_parent can't be true when updating page to be not deleted.")
        elif self.deleted is True:
            if self.deleted_at is None:
                raise ValueError("deleted_at must be present when updating page to be deleted.")

        return self


class GetPageSchema(BaseModelSchema):
    uuid: str
    user_id: int
    parent_uuid: str
    children: List[str]
    properties: PageProperties
    deleted: bool
    deleted_at: Optional[datetime]
    deleted_by_parent: bool


class CreateSpaceSchema(BaseModelSchema):
    uuid: str
    user_id: int
    parent_uuid: str
    children: List[str] = Field(default_factory=lambda: [])
    properties: SpaceProperties
    deleted: bool = False
    deleted_at: Optional[datetime] = None
    deleted_by_parent: bool = False

    @model_validator(mode='after')
    def validate_fields(self) -> 'CreateSpaceSchema':
        if len(self.children) > 0:
            raise ValueError("Length of children can't be greater than 0 when creating an object.")
        if self.deleted is True:
            raise ValueError("deleted can't be true when creating space.")
        elif self.deleted_at is not None:
            raise ValueError("deleted_at can't be present when creating space.")
        elif self.deleted_by_parent is True:
            raise ValueError("deleted_by_parent can't be true when creating space.")

        return self


class UpdateSpaceSchema(BaseModelSchema):
    uuid: str
    user_id: int
    parent_uuid: Optional[str] = None
    children: Optional[List[str]] = None
    properties: Optional[SpaceProperties] = None
    deleted: Optional[bool] = None
    deleted_at: Optional[datetime] = None
    deleted_by_parent: Optional[bool] = None

    @model_validator(mode='after')
    def check_fields_present(self) -> 'UpdateSpaceSchema':
        if all(value is None for field, value in self.__dict__.items() if field not in {'uuid', 'user_id'}):
            raise ValueError("All fields except uuid are None in UpdateCardSchema.")

        if self.deleted is False:
            if self.deleted_at is not None:
                raise ValueError("deleted_at can't be present when updating space to be not deleted.")
            elif self.deleted_by_parent is True:
                raise ValueError("deleted_by_parent can't be true when updating space to be not deleted.")
        elif self.deleted is True:
            if self.deleted_at is None:
                raise ValueError("deleted_at must be present when updating space to be deleted.")

        return self


class GetSpaceSchema(BaseModelSchema):
    uuid: str
    user_id: int
    parent_uuid: str
    children: List[str]
    properties: SpaceProperties
    deleted: bool
    deleted_at: Optional[datetime]
    deleted_by_parent: bool


class CreateSiteSchema(BaseModelSchema):
    uuid: str = Field(default_factory=lambda: str(uuid.uuid4()))
    user_id: int
    children: List[str] = Field(default_factory=lambda: [])
    private_url: str = Field(default_factory=lambda: str(uuid.uuid4()))
    public_url: str = Field(default_factory=lambda: str(uuid.uuid4()))
    properties: SiteProperties

    @model_validator(mode='after')
    def validate_fields(self) -> 'CreateSiteSchema':
        if len(self.children) > 0:
            raise ValueError("Length of children can't be greater than 0 when creating an object.")

        return self


class UpdateSiteSchema(BaseModelSchema):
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
