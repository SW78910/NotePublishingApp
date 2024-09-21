from typing import Optional, List
from pydantic import BaseModel, Field, model_validator


class UserBase(BaseModel):
    class Config:
        orm_mode = True
        extra = "forbid"


class UserCreate(UserBase):
    uuid: str
    email: str
    password: str
    confirmed: bool
    deleted: bool = False


class UserRead(UserBase):
    id: int
    uuid: str
    email: str
    confirmed: bool
    deleted: bool


class UserUpdate(UserBase):
    uuid: Optional[str]
    password: Optional[str]
    confirmed: Optional[bool]
    deleted: Optional[bool]

    @model_validator(mode='after')
    def check_fields_present(self) -> 'UserUpdate':
        if not self.__fields_set__:
            raise ValueError("At least one field must be set")
        return self



