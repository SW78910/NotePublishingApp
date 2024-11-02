"""This file is responsible for deleting users."""
from flask.views import MethodView, request
from pydantic import ValidationError

from api.global_schemas.token_headers_schema import TokenHeadersSchema
from data_layer.models.helper_functions.users.user_actions import UserActions
from data_layer.database import dal
from auth.users.jwt_manager import JwTManager
from api.errors.error_handling import handle_server_errors
from api.auth.schemas.update_name_schema import UpdateNameSchema
from data_layer.schemas.users.user_schemas import UserUpdate


class UserUpdateName(MethodView):
    """
    This class is responsible for deleting users.
    """

    @handle_server_errors
    def post(self):
        """
        Does all necessary endpoints checks then calls the http_call_post method
        if one of those endpoints checks passes.

        Returns:
            (Dict, int) response body and status code based on if it was a success or not
        """
        try:
            token_schema = TokenHeadersSchema(token=request.headers["token"])
        except ValidationError:
            return {}, 404

        data = request.json
        try:
            schema = UpdateNameSchema(**data)
        except ValidationError:
            return {}, 404

        jwt_data = JwTManager().decode(encoded_token=token_schema.token)
        if jwt_data is None:
            return {"Error": "JWT Invalid"}, 401
        user_id = jwt_data["user_id"]

        user_update = UserUpdate.model_validate({
            "user_id": user_id,
            "name": schema.new_name
        })
        user_actions = UserActions(session=dal.session())

        try:
            user_actions.update(user_update=user_update)
        except Exception as e:
            return {"Error updating user": f"{e}"}, 500

        try:
            user = user_actions.get(user_id=user_id)
        except Exception as e:
            return {"Error": f"{e}"}, 401

        return {
            "email": user.email,
            "name": user.name
        }, 201
