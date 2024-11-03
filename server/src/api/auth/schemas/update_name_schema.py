from pydantic import BaseModel


class UpdateNameSchema(BaseModel):
    """This class specifies the schema for the user_update_name endpoint."""
    new_name: str
