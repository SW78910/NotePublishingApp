from pydantic import BaseModel


class PasswordResetSchema(BaseModel):
    """This class specifies the schema for the password_reset_post endpoint."""
    unique_id: str
    password: str
