"""This file is responsible for logging a user in."""
from flask.views import MethodView, request
from pydantic import ValidationError

from api.auth.schemas.login_schema import LoginSchema
from data_layer.models.helper_functions.users.user_actions import UserActions
from data_layer.database import dal
from auth.users.jwt_manager import JwTManager
from api.errors.error_handling import handle_server_errors
from data_layer.schemas.users.user_schemas import UserUpdate


class UserLogin(MethodView):

    @handle_server_errors
    def get(self):
        """
        Logs a user in.
        """
        data = request.json
        try:
            schema = LoginSchema(**data)
        except ValidationError:
            return {}, 404

        user_actions = UserActions(session=dal.session())
        try:
            user = user_actions.get(email=schema.email)
        except Exception as e:
            return {"Error": f"{e}"}, 401

        if not user.confirmed:
            return {"Error": "User must be confirmed to login"}, 401

        if user.deleted is True:
            user_update = UserUpdate.model_validate({
                "id": user.id,
                "deleted": False
            })
            user_actions.update(user_update=user_update)

        updated_user = user_actions.get(user_id=user.id, include_password=True)
        if not updated_user.verify_password(password=schema.password):
            return {"Error": "Password Invalid"}, 401

        jwt = JwTManager(user_id=user.id).encode()

        return {"jwt": jwt}, 200
