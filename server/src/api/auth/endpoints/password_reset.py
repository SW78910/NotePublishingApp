"""This file is responsible for a endpoints requesting to reset their password."""
from flask.views import MethodView, request
import uuid
from pydantic import ValidationError
from api.auth.schemas.password_reset_schema import PasswordResetSchema

from data_layer.database import dal
from data_layer.models.helper_functions.users.user_actions import UserActions
from data_layer.schemas.users.user_schemas import UserUpdate
from api.errors.error_handling import handle_server_errors
from auth.users.password_hashing import hash_password


class PasswordResetPost(MethodView):
    @handle_server_errors
    def post(self):
        """
        Sends the endpoints a password reset email.

        :return: ((Dict, int)) empty payload with a http status
        """
        data = request.json
        try:
            schema = PasswordResetSchema(**data)
        except ValidationError:
            return {}, 404

        user_actions = UserActions(session=dal.session())
        try:
            user = user_actions.get(uuid=schema.unique_id)
        except Exception as e:
            return {"Error": f"{e}"}, 401

        if user.confirmed is False:
            return {"Error": "User must be confirmed before resetting password"}, 401

        if user.deleted is True:
            return {"Error": "User deleted"}, 401

        hashed_password = hash_password(plain_password=schema.password)
        new_uuid = str(uuid.uuid4())

        user_update = UserUpdate.model_validate({
            "user_id": user.id,
            "uuid": new_uuid,
            "password": hashed_password
        })
        user_actions.update(user_update=user_update)

        return {}, 201

