from pydantic import BaseModel


class LoginSchema(BaseModel):
    """This class specifies the schema for the user_login endpoint."""
    email: str
    password: str
