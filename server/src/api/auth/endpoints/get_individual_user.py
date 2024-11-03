"""This file defines the endpoint for getting an individual user."""
from flask.views import MethodView, request
from pydantic import ValidationError
import uuid

from api.global_schemas.token_headers_schema import TokenHeadersSchema
from data_layer.database import dal
from data_layer.models.helper_functions.users.user_actions import UserActions
from data_layer.schemas.users.user_schemas import UserUpdate
from api.errors.error_handling import handle_server_errors
from auth.users.jwt_manager import JwTManager


class GetIndividualUser(MethodView):

    @handle_server_errors
    def get(self):
        """
        Gets an individual user.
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
            user = user_actions.get(include_password=True, user_id=user_id)
        except Exception as e:
            return {"Error": f"{e}"}, 401

        if user.deleted is True:
            return {"Error": "User deleted"}, 401

        if user.confirmed is False:
            return {"Error": "User not confirmed"}, 401

        return {
            "name": user.name,
            "email": user.email
        }, 200
