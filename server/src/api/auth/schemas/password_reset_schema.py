"""This file specifies the schema for the password_reset_post endpoint."""
from marshmallow import Schema, fields


class PasswordResetSchema(Schema):
    """This class specifies the schema for the password_reset_post endpoint."""
    token = fields.Str(required=True)
    password = fields.Str(required=True)



