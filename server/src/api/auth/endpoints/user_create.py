"""This file is responsible for creating users."""
from flask.views import MethodView, request
from marshmallow import ValidationError

from api.auth.schemas.user_create_schema import UserCreateSchema
from data_layer.database import dal
from data_layer.models.helper_functions.users.user_actions import UserActions
from data_layer.schemas.users.user_schemas import UserCreate
from api.errors.error_handling import handle_server_errors


class UserCreatePost(MethodView):
    """
    This class is responsible for managing user creation.
    """

    @handle_server_errors
    def post(self):
        """
        Creates a user.

        Returns:
            (Dict, int): a response body and status code for the request
        """
        data = request.json
        try:
            schema = UserCreateSchema().load(data)
        except ValidationError:
            return {}, 404

        new_user = UserCreate(email=schema["email"], password=schema["password"])
        user_actions = UserActions(session=dal.session())
        new_user = user_actions.create(new_user=new_user)

        return {"uuid": new_user.uuid}, 201


