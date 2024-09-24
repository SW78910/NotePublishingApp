"""This file specifies the schema for the user_confirm endpoint."""
from marshmallow import Schema, fields


class UserConfirmSchema(Schema):
    """This class specifies the schema for the user_confirm endpoint."""
    token = fields.Str(required=True)
