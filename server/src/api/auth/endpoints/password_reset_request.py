"""This file is responsible for a endpoints requesting to reset their password."""
from flask.views import MethodView, request
from pydantic import ValidationError
import uuid

from api.auth.schemas.password_reset_request_schema import PasswordResetRequestSchema

from data_layer.database import dal
from data_layer.models.helper_functions.users.user_actions import UserActions
from data_layer.schemas.users.user_schemas import UserUpdate
from api.errors.error_handling import handle_server_errors
from auth.emails.password_reset import PasswordResetEmail
from auth.emails.utils import is_email_rate_limited, is_in_production


class PasswordResetRequestPost(MethodView):
    @handle_server_errors
    def post(self):
        """
        Sends the endpoints a password reset email.

        :return: ((Dict, int)) empty payload with a http status
        """
        data = request.json
        try:
            schema = PasswordResetRequestSchema(**data)
        except ValidationError:
            return {}, 404

        user_actions = UserActions(session=dal.session())
        try:
            user = user_actions.get(email=schema.email)
        except Exception as e:
            return {"Error": f"{e}"}, 401

        new_uuid = str(uuid.uuid4())

        if user.confirmed is False:
            return {"Error": "User must be confirmed before requesting password reset"}, 401

        if user.deleted is True:
            return {"Error": "User deleted"}, 401

        user_update = UserUpdate.model_validate({
            "user_id": user.id,
            "uuid": new_uuid
        })
        user_actions.update(user_update=user_update)
        updated_user = user_actions.get(user_id=user.id)

        if is_email_rate_limited(email=schema.email) is True:
            return {}, 200
        if is_in_production() is False:
            return {"Info": "Not rate limited"}, 200

        email = PasswordResetEmail(
            unique_id=updated_user.uuid,
            recipient_email=updated_user.email,
            name=updated_user.name
        )
        email.send()

        return {}, 201

