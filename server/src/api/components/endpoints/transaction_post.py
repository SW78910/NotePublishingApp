"""This file is responsible for a endpoints requesting to reset their password."""
from flask.views import MethodView, request
import uuid
from pydantic import ValidationError

from data_layer.transactions.operations import parse_operation
from api.global_schemas.token_headers_schema import TokenHeadersSchema
from data_layer.database import dal
from data_layer.models.helper_functions.users.user_actions import UserActions
from data_layer.schemas.users.user_schemas import UserUpdate
from api.errors.error_handling import handle_server_errors
from auth.users.password_hashing import hash_password
from auth.users.jwt_manager import JwTManager


class TransactionPost(MethodView):
    @handle_server_errors
    def post(self):
        """
        Sends the endpoints a password reset email.

        :return: ((Dict, int)) empty payload with a http status
        """
        try:
            token_schema = TokenHeadersSchema(token=request.headers["token"])
        except ValidationError:
            return {}, 404

        data = request.json
        try:
            parse_operation(data)
        except ValidationError:
            return {}, 404

        jwt_data = JwTManager().decode(encoded_token=token_schema.token)
        user_id = jwt_data["user_id"]




        user_actions = UserActions(session=dal.session())
        user = user_actions.get(uuid=schema.unique_id)

        if user.confirmed is False:
            return {"Error": "User must be confirmed before resetting password"}, 401

        if user.deleted is True:
            return {"Error": "User deleted"}, 401

        hashed_password = hash_password(plain_password=schema["password"])
        new_uuid = uuid.uuid4()

        user_update = UserUpdate(user_id=user.id, uuid=new_uuid, password=hashed_password)
        user_actions.update(user_update=user_update)

        return {}, 201


