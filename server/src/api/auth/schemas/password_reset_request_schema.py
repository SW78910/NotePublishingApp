"""This file specifies the schema for the password_reset_request endpoint."""
from marshmallow import Schema, fields


class PasswordResetRequestSchema(Schema):
    """This class specifies the schema for the password_reset_request endpoint."""
    email = fields.Str(required=True)



