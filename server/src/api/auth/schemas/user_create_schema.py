from pydantic import BaseModel, EmailStr


class UserCreateSchema(BaseModel):
    """This class specifies the schema for the user_create endpoint."""
    name: str
    email: EmailStr
    password: str
