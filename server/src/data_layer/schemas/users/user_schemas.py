"""Defines the schemas relating to users. Note - the validators mean use model_validate when creating all these
schemas."""
from typing import Optional, List, Dict, Any
from pydantic import BaseModel, Field, model_validator, field_validator, ValidationInfo, EmailStr
import bcrypt
import uuid
from auth.users.password_hashing import hash_password
from uuid import uuid4
from uuid import UUID


class UserBase(BaseModel):
    """
    Base model from which rest of file inherits.
    """
    class Config:
        from_attributes = True
        extra = "forbid"


class UserCreate(UserBase):
    """
    User create schema for creating users.
    """
    uuid: UUID = Field(default_factory=lambda: uuid4())
    name: str
    email: EmailStr
    password: str
    confirmed: bool = False
    deleted: bool = False

    @field_validator("password")
    def validate_password(cls, value):
        """
        Validator for the schema.
        """
        if len(value) > 72:
            raise ValueError("Password must be less than 72 characters long")

        hashed_password = hash_password(plain_password=value)
        return hashed_password


class UserRead(UserBase):
    """
    Schema for getting users.
    """
    id: int
    name: str
    uuid: UUID
    email: EmailStr
    confirmed: bool
    deleted: bool
    password: Optional[str] = None

    @model_validator(mode='after')
    def moderate_password(self, info: ValidationInfo) -> 'UserRead':
        """
        Validator that determines whether to include the password in the schema or not.
        """
        if info.context:
            include_password = info.context.get('include_password')
        else:
            include_password = False

        if not include_password:
            self.password = None
        return self

    def verify_password(self, password: str) -> bool:
        """
        Verifies the password for a user.
        """
        if not self.password:
            raise ValueError("Password must be present on UserRead schema to verify it.")

        password_bytes = password.encode('utf-8')
        hashed_bytes = self.password.encode('utf-8')

        if bcrypt.checkpw(password_bytes, hashed_bytes):
            return True
        else:
            return False


class UserUpdate(UserBase):
    """
    Updates a user.
    """
    id: int
    name: Optional[str] = None
    uuid: Optional[UUID] = None
    password: Optional[str] = None
    confirmed: Optional[bool] = None
    deleted: Optional[bool] = None

    @model_validator(mode='after')
    def check_fields_present(self) -> 'UserUpdate':
        """
        Validates the schema.
        """
        if all(value is None for value in (self.uuid, self.password, self.confirmed, self.deleted, self.name)):
            raise ValueError("All values except user_id are None in UserUpdate schema.")
        return self


