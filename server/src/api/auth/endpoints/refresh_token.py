"""This file is responsible for deleting users."""
from flask.views import MethodView, request
from pydantic import ValidationError

from api.global_schemas.token_headers_schema import TokenHeadersSchema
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
            token_schema = TokenHeadersSchema(token=request.headers["token"])
        except ValidationError:
            return {}, 404

        jwt_data = JwTManager().decode(encoded_token=token_schema.token)
        if jwt_data is None:
            return {"Error": "JWT Invalid"}, 401
        user_id = jwt_data["user_id"]
        new_jwt = JwTManager(user_id=user_id).encode()

        return {"new_jwt": new_jwt}, 201
