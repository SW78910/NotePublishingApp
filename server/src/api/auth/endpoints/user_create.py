"""This file is responsible for creating users."""
from flask.views import MethodView, request
from pydantic import ValidationError

from api.auth.schemas.user_create_schema import UserCreateSchema
from data_layer.database import dal
from data_layer.models.helper_functions.users.user_actions import UserActions
from data_layer.schemas.users.user_schemas import UserCreate
from api.errors.error_handling import handle_server_errors
from auth.emails.confirmation import ConfirmationEmail
from auth.emails.utils import is_email_rate_limited, is_in_production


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
            schema = UserCreateSchema(**data)
        except ValidationError:
            return {}, 404

        new_user = UserCreate.model_validate({
            "name": schema.name,
            "email": schema.email,
            "password": schema.password
        })

        user_actions = UserActions(session=dal.session())

        try:
            new_user = user_actions.create(new_user=new_user)
        except ValueError as e:
            return {"Error": f"{e}"}, 500

        if is_email_rate_limited(email=schema.email) is True:
            return {}, 200
        if is_in_production() is False:
            return {"Info": "Not rate limited"}, 200

        email = ConfirmationEmail(
            unique_id=new_user.uuid,
            recipient_email=new_user.email,
            name=new_user.name
        )
        email.send()

        return {
            "name": new_user.name,
            "email": new_user.email
        }, 201


