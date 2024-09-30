"""This file is responsible for a endpoints requesting to reset their password."""
from flask.views import MethodView, request
import uuid
from pydantic import ValidationError

from data_layer.transactions.operations import parse_operation
from data_layer.transactions.transactions_post import TransactionsPost
from api.global_schemas.token_headers_schema import TokenHeadersSchema
from api.errors.error_handling import handle_server_errors
from auth.users.jwt_manager import JwTManager
from data_layer.transactions.operations import HardDeleteOperation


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

        jwt_data = JwTManager().decode(encoded_token=token_schema.token)
        user_id = jwt_data["user_id"]

        data = request.json
        data["user_id"] = user_id

        try:
            operation = parse_operation(data)
        except ValidationError:
            return {}, 404

        if operation.type == HardDeleteOperation:
            if TransactionsPost(operation=operation).apply_operation():
                return {}, 201

        record_map = TransactionsPost(operation=operation).apply_operation()
        return_body = record_map.schema.model_dump()

        return return_body, 201


