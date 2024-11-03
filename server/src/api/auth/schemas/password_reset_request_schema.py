from pydantic import BaseModel, EmailStr


class PasswordResetRequestSchema(BaseModel):
    """This class specifies the schema for the password_reset_request endpoint."""
    email: EmailStr
