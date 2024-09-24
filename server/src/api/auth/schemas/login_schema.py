"""This file specifies the schema for the user_login endpoint."""
from marshmallow import Schema, fields


class LoginSchema(Schema):
    """This class specifies the schema for the user_login endpoint."""
    username = fields.Str(required=True)
    password = fields.Str(required=True)
