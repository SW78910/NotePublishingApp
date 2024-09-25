"""This file specifies the schema for the user_login endpoint."""
from marshmallow import Schema, fields


class UpdateNameSchema(Schema):
    """This class specifies the schema for the user_login endpoint."""
    new_name = fields.Str(required=True)
