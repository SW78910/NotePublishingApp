from typing import List, Optional
from pydantic import BaseModel, model_validator
from data_layer.schemas.sites.site_properties import SiteProperties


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
