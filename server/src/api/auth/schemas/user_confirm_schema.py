"""This file specifies the schema for the user_confirm endpoint."""
from marshmallow import Schema, fields


class UserConfirmSchema(Schema):
    """This class specifies the schema for the user_confirm endpoint."""
    unique_id = fields.Str(required=True)
