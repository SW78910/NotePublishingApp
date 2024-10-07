"""This file defines the endpoint for confirming the endpoints's email address."""
from flask.views import MethodView, request
from pydantic import ValidationError
import uuid

from api.auth.schemas.user_confirm_schema import UserConfirmSchema
from data_layer.database import dal
from data_layer.models.helper_functions.users.user_actions import UserActions
from data_layer.schemas.users.user_schemas import UserUpdate
from api.errors.error_handling import handle_server_errors


class UserConfirmPost(MethodView):
    @handle_server_errors
    def post(self):
        """
        Confirms the endpoints if they supply a token that is the same as the unique ID

        Returns:
            ((Dict, int)) empty payload with a http status
        """
        data = request.json
        try:
            schema = UserConfirmSchema(**data)
        except ValidationError:
            return {}, 404

        user_actions = UserActions(session=dal.session())
        try:
            user = user_actions.get(uuid=schema.unique_id)
        except Exception as e:
            return {"Error": f"{e}"}, 401

        if user.deleted is True:
            return {"Error": "User deleted"}, 401

        if user.confirmed is True:
            return {"Error": "User already confirmed"}, 401

        new_uuid = str(uuid.uuid4())

        update_user = UserUpdate.model_validate({
            "user_id": user.id,
            "uuid": new_uuid,
            "confirmed": True
        })
        user_actions.update(user_update=update_user)

        return {}, 201
