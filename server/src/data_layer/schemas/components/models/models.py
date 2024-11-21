"""Pydantic models representing our models. Note - the validators mean use model_validate when creating all these
schemas."""
from typing import List, Optional
from pydantic import BaseModel, model_validator, Field, field_validator
from data_layer.schemas.components.properties.block import BlockProperties
from data_layer.schemas.components.properties.card import CardProperties
from data_layer.schemas.components.properties.page import PageProperties
from data_layer.schemas.components.properties.space import SpaceProperties
from data_layer.schemas.components.properties.site import SiteProperties
from datetime import datetime, timedelta
from uuid import uuid4
from uuid import UUID


class BaseModelSchema(BaseModel):
    """
    Base model schema from which all schemas in this file inherit.
    """
    class Config:
        from_attributes = True
        extra = "forbid"

    @model_validator(mode='after')
    def validate_datetime_fields(cls, values: dict) -> dict:
        """
        Validates that all datetime fields in the model are timezone-aware and in UTC.
        """
        for field_name, value in values.items():
            if isinstance(value, datetime):
                # Check if datetime is timezone-aware
                if value.tzinfo is None or value.tzinfo.utcoffset(value) is None:
                    raise ValueError(f"Field '{field_name}' must be timezone-aware")
                # Check if datetime is in UTC
                if value.utcoffset() != timedelta(0):
                    raise ValueError(f"Field '{field_name}' must be in UTC")
        return values


class CreateBlockSchema(BaseModelSchema):
    """
    Schema used for creating a block.
    """
    uuid: UUID
    user_id: int
    version: int = 0
    properties: BlockProperties
    parent_block_uuid: Optional[UUID] = None
    parent_card_uuid: Optional[UUID] = None
    children: List[UUID] = Field(default_factory=lambda: [])
    deleted: bool = False
    deleted_at: Optional[datetime] = None
    deleted_by_parent: bool = False

    @model_validator(mode='after')
    def validate_fields(self) -> 'CreateBlockSchema':
        """
        Validator run after the model is created.
        """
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

        if self.version != 0:
            raise ValueError("Version must be 0 when creating block.")

        return self


class UpdateBlockSchema(BaseModelSchema):
    """
    Schema used for updating a block.
    """
    uuid: UUID
    user_id: int
    version: Optional[int] = None
    properties: Optional[BlockProperties] = None
    parent_block_uuid: Optional[UUID] = None
    parent_card_uuid: Optional[UUID] = None
    children: Optional[List[UUID]] = None
    deleted: Optional[bool] = None
    deleted_at: Optional[datetime] = None
    deleted_by_parent: Optional[bool] = None

    @model_validator(mode='after')
    def check_fields_present(self) -> 'UpdateBlockSchema':
        """
        Validator that runs after the model has been created.
        """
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
    """
    Schema for getting a block.
    """
    uuid: UUID
    user_id: int
    version: int
    properties: BlockProperties
    parent_block_uuid: Optional[UUID]
    parent_card_uuid: Optional[UUID]
    children: List[UUID]
    deleted: bool
    deleted_at: Optional[datetime]
    deleted_by_parent: bool

    @model_validator(mode='after')
    def validate_fields(self) -> 'GetBlockSchema':
        """
        Validator run after the model is created.
        """
        if self.parent_block_uuid is None and self.parent_card_uuid is None:
            raise ValueError("Both parent block uuid and card uuid are None in CreateBlockSchema.")
        elif self.parent_block_uuid and self.parent_card_uuid:
            raise ValueError("Both parent block uuid and card uuid are present in CreateBlockSchema.")

        return self


class CreateCardSchema(BaseModelSchema):
    """
    Schema for creating a card.
    """
    uuid: UUID
    user_id: int
    version: int = 0
    parent_uuid: UUID
    children: List[UUID] = Field(default_factory=lambda: [])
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
        """
        Validator that runs after the model has been created.
        """
        if len(self.children) > 0:
            raise ValueError("Length of children can't be greater than 0 when creating an object.")
        if self.deleted is True:
            raise ValueError("deleted can't be true when creating card.")
        elif self.deleted_at is not None:
            raise ValueError("deleted_at can't be present when creating card.")
        elif self.deleted_by_parent is True:
            raise ValueError("deleted_by_parent can't be true when creating card.")
        elif self.version != 0:
            raise ValueError("Version must be 0 when creating card.")

        return self


class UpdateCardSchema(BaseModelSchema):
    """
    This schema updates a card.
    """
    uuid: UUID
    user_id: int
    version: Optional[int] = None
    parent_uuid: Optional[UUID] = None
    children: Optional[List[UUID]] = None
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
        """
        Validator that runs after the model has been created.
        """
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
    """
    This schema gets a card.
    """
    uuid: UUID
    user_id: int
    version: int
    parent_uuid: UUID
    children: List[UUID]
    properties: CardProperties
    width: int
    height: int
    x_position: int
    y_position: int
    deleted: bool
    deleted_at: Optional[datetime]
    deleted_by_parent: bool


class CreatePageSchema(BaseModelSchema):
    """
    This schema creates a page.
    """
    uuid: UUID
    user_id: int
    version: int = 0
    parent_uuid: UUID
    children: List[UUID] = Field(default_factory=lambda: [])
    properties: PageProperties
    deleted: bool = False
    deleted_at: Optional[datetime] = None
    deleted_by_parent: bool = False

    @model_validator(mode='after')
    def validate_fields(self) -> 'CreatePageSchema':
        """
        Validator that runs after the model has been created.
        """
        if len(self.children) > 0:
            raise ValueError("Length of children can't be greater than 0 when creating an object.")
        if self.deleted is True:
            raise ValueError("deleted can't be true when creating page.")
        elif self.deleted_at is not None:
            raise ValueError("deleted_at can't be present when creating page.")
        elif self.deleted_by_parent is True:
            raise ValueError("deleted_by_parent can't be true when creating page.")
        if self.version != 0:
            raise ValueError("Version must be 0 when creating page.")

        return self


class UpdatePageSchema(BaseModelSchema):
    """
    This schema updates a page.
    """
    uuid: UUID
    user_id: int
    version: Optional[int] = None
    parent_uuid: Optional[UUID] = None
    children: Optional[List[UUID]] = None
    properties: Optional[PageProperties] = None
    deleted: Optional[bool] = None
    deleted_at: Optional[datetime] = None
    deleted_by_parent: Optional[bool] = None

    @model_validator(mode='after')
    def check_fields_present(self) -> 'UpdatePageSchema':
        """
        Validator that runs after the model has been created.
        """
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
    """
    This schema gets a page.
    """
    uuid: UUID
    user_id: int
    version: int
    parent_uuid: UUID
    children: List[UUID]
    properties: PageProperties
    deleted: bool
    deleted_at: Optional[datetime]
    deleted_by_parent: bool


class CreateSpaceSchema(BaseModelSchema):
    """
    This schema creates a space.
    """
    uuid: UUID
    user_id: int
    version: int = 0
    parent_uuid: UUID
    children: List[UUID] = Field(default_factory=lambda: [])
    properties: SpaceProperties
    active: bool = False
    deleted: bool = False
    deleted_at: Optional[datetime] = None
    deleted_by_parent: bool = False

    @model_validator(mode='after')
    def validate_fields(self) -> 'CreateSpaceSchema':
        """
        Validator that runs after the model has been created.
        """
        if len(self.children) > 0:
            raise ValueError("Length of children can't be greater than 0 when creating an object.")
        if self.deleted is True:
            raise ValueError("deleted can't be true when creating space.")
        elif self.deleted_at is not None:
            raise ValueError("deleted_at can't be present when creating space.")
        elif self.deleted_by_parent is True:
            raise ValueError("deleted_by_parent can't be true when creating space.")
        elif self.active is True:
            raise ValueError("active can't be true when creating space.")
        elif self.version != 0:
            raise ValueError("Version must be 0 when creating space.")

        return self


class UpdateSpaceSchema(BaseModelSchema):
    """
    This schema updates a space.
    """
    uuid: UUID
    user_id: int
    version: int
    parent_uuid: Optional[UUID] = None
    children: Optional[List[UUID]] = None
    properties: Optional[SpaceProperties] = None
    active: Optional[bool] = None
    deleted: Optional[bool] = None
    deleted_at: Optional[datetime] = None
    deleted_by_parent: Optional[bool] = None

    @model_validator(mode='after')
    def check_fields_present(self) -> 'UpdateSpaceSchema':
        """
        Validator that runs after the model has been created.
        """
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
    """
    This schema gets a space.
    """
    uuid: UUID
    user_id: int
    version: int
    parent_uuid: UUID
    children: List[UUID]
    properties: SpaceProperties
    active: bool
    deleted: bool
    deleted_at: Optional[datetime]
    deleted_by_parent: bool


class CreateSiteSchema(BaseModelSchema):
    """
    This schema creates a site.
    """
    uuid: UUID = Field(default_factory=lambda: uuid4())
    user_id: int
    version: int = 0
    children: List[UUID] = Field(default_factory=lambda: [])
    private_url: UUID = Field(default_factory=lambda: uuid4())
    public_url: UUID = Field(default_factory=lambda: uuid4())
    properties: SiteProperties

    @model_validator(mode='after')
    def validate_fields(self) -> 'CreateSiteSchema':
        """
        Validator that runs after the model has been created.
        """
        if len(self.children) > 0:
            raise ValueError("Length of children can't be greater than 0 when creating an object.")
        elif self.version != 0:
            raise ValueError("Version must be 0 when creating site.")

        return self


class UpdateSiteSchema(BaseModelSchema):
    """
    This schema updates a site.
    """
    uuid: UUID
    user_id: int
    version: Optional[int] = None
    children: Optional[List[UUID]] = None
    public_url: Optional[str] = None
    properties: Optional[SiteProperties] = None

    @model_validator(mode='after')
    def check_fields_present(self) -> 'UpdateSiteSchema':
        """
        Validator that runs after the model has been created.
        """
        if all(value is None for field, value in self.__dict__.items() if field not in {'uuid', 'user_id'}):
            raise ValueError("All fields except uuid and user_id are None in UpdateSiteSchema.")
        return self


class GetSiteSchema(BaseModelSchema):
    """
    This schema gets a site.
    """
    uuid: UUID
    user_id: int
    version: int
    children: List[UUID]
    private_url: str
    public_url: str
    properties: SiteProperties
