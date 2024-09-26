from pydantic import BaseModel


class UpdateNameSchema(BaseModel):
    """This class specifies the schema for updating the user's name."""
    new_name: str
