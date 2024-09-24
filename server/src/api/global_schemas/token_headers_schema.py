"""This file specifies the schema for the token passed to each endpoint through the headers."""
from marshmallow import Schema, fields


class TokenHeadersSchema(Schema):
    """This class specifies the schema for the token passed to each endpoint through the headers."""
    token = fields.Str(required=True)

