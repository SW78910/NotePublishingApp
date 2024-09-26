from pydantic import BaseModel


class UserConfirmSchema(BaseModel):
    """This class specifies the schema for the user_confirm endpoint."""
    unique_id: str
