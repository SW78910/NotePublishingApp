from pydantic import BaseModel


class PasswordResetSchema(BaseModel):
    """This class specifies the schema for the password_reset endpoint."""
    unique_id: str
    password: str
