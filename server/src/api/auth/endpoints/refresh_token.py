"""This file is responsible for refreshing a user's JWT token."""
from flask.views import MethodView, request
from pydantic import ValidationError

from api.global_schemas.token_headers_schema import TokenHeadersSchema
from auth.users.jwt_manager import JwTManager
from errors.api_error_handling import handle_server_errors


class RefreshTokenPost(MethodView):

    @handle_server_errors
    def post(self):
        """
        Responsible for a user refreshing their JWT token.
        """
        try:
            token_schema = TokenHeadersSchema(token=request.headers["token"])
        except ValidationError:
            return {}, 404

        jwt_data = JwTManager().decode(encoded_token=token_schema.token)
        if jwt_data is None:
            return {"Error": "JWT Invalid"}, 401
        user_id = jwt_data["user_id"]
        new_jwt = JwTManager(user_id=user_id).encode()

        return {"new_jwt": new_jwt}, 201
