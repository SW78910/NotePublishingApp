"""This file is responsible for deleting users."""
from flask.views import MethodView, request
from pydantic import ValidationError

from api.global_schemas.token_headers_schema import TokenHeadersSchema
from data_layer.database import dal
from data_layer.models.helper_functions.users.user_actions import UserActions
from data_layer.schemas.users.user_schemas import UserUpdate
from api.errors.error_handling import handle_server_errors
from auth.users.jwt_manager import JwTManager


class UserSoftDeletePost(MethodView):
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

        jwt_data = JwTManager().decode(encoded_token=token_schema.token)
        if jwt_data is None:
            return {"Error": "JWT Invalid"}, 401
        user_id = jwt_data["user_id"]

        user_actions = UserActions(session=dal.session())
        try:
            user = user_actions.get(user_id=user_id)
        except Exception as e:
            return {"Error": f"{e}"}, 401

        if user.confirmed is False:
            return {"Error": "User must be confirmed before resetting password"}, 401

        if user.deleted is True:
            return {"Error": "User already deleted"}, 401

        update_user = UserUpdate.model_validate({
            "user_id": user.id,
            "deleted": True
        })
        user_actions.update(user_update=update_user)

        return {}, 201

