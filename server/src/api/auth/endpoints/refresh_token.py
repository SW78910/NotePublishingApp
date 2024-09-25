"""This file is responsible for deleting users."""
from flask.views import MethodView, request
from marshmallow import Schema, ValidationError

from api.global_schemas.token_headers_schema import TokenHeadersSchema

from data_layer.models.helper_functions.users.user_actions import UserActions
from data_layer.database import dal
from auth.users.jwt_manager import JwTManager
from api.errors.error_handling import handle_server_errors


class RefreshTokenPost(MethodView):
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
            token_schema = TokenHeadersSchema().load({"token": request.headers["token"]})
        except ValidationError:
            return {}, 404

        jwt_data = token_schema["token"].decode
        user_id = jwt_data["user_id"]
        new_jwt = JwTManager(user_id=user_id).encode()

        return {"new_token": new_jwt}, 201
