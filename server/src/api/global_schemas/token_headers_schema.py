from pydantic import BaseModel


class TokenHeadersSchema(BaseModel):
    """This class specifies the schema for the token passed to each endpoint through the headers."""
    token: str
