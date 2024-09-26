from typing import Optional, List, Dict, Any
from pydantic import BaseModel, Field, model_validator, field_validator, ValidationInfo, EmailStr
import bcrypt
import uuid
from auth.users.password_hashing import hash_password


class UserBase(BaseModel):
    class Config:
        from_attributes = True
        extra = "forbid"


class UserCreate(UserBase):
    uuid: str = str(uuid.uuid4())
    name: str
    email: EmailStr
    password: str
    confirmed: bool = False
    deleted: bool = False

    @field_validator("password")
    def validate_password(cls, value):
        if len(value) > 72:
            raise ValueError("Password must be less than 72 characters long")

        hashed_password = hash_password(plain_password=value)
        return hashed_password


class UserRead(UserBase):
    id: int
    name: str
    uuid: str
    email: EmailStr
    confirmed: bool
    deleted: bool
    password: Optional[str] = None

    @model_validator(mode='before')
    @classmethod
    def moderate_password(cls, data: Dict[str, Any], info: ValidationInfo) -> Dict[str, Any]:
        """
        This means that to instantiate the UserRead class use model_validate and pass in context.
        Use exclude_none=True whenever dumping this model into a dict.
        """
        include_password = False
        if info.context:
            include_password = info.context.get('include_password')

        if not include_password and 'password' in data:
            del data['password']
        return data

    def verify_password(self, password: str) -> bool:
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
    se exclude_none=True whenever dumping this model into a dict.
    """
    user_id: int
    name: Optional[str] = None
    uuid: Optional[str] = None
    password: Optional[str] = None
    confirmed: Optional[bool] = None
    deleted: Optional[bool] = None

    @model_validator(mode='after')
    def check_fields_present(self) -> 'UserUpdate':
        if all(value is None for value in (self.uuid, self.password, self.confirmed, self.deleted)):
            raise ValueError("All values except user_id are None in UserUpdate schema.")
        return self


