"""This file specifies the schema for the user_create endpoint."""
from marshmallow import Schema, fields


class UserCreateSchema(Schema):
    """This class specifies the schema for the user_create endpoint."""
    email = fields.Str(required=True)
    password = fields.Str(required=True)
