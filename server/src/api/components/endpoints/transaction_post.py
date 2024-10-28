"""This file is responsible for a endpoints requesting to reset their password."""
from flask.views import MethodView, request
import uuid
from pydantic import ValidationError
import logging

from data_layer.transactions.operations import parse_post_operation_list, format_operation_list_results
from data_layer.transactions.transaction_manager import TransactionManager
from api.global_schemas.token_headers_schema import TokenHeadersSchema
from api.errors.error_handling import handle_server_errors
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

        jwt_data = JwTManager().decode(encoded_token=token_schema.token)
        user_id = jwt_data["user_id"]

        incoming_operations = request.json()
        for operation in incoming_operations:
            operation["user_id"] = user_id

        try:
            operations = parse_post_operation_list(incoming_operations=incoming_operations)
        except Exception as e:
            logging.error("Error parsing operation: %s", str(e))
            return {"Error": "Error parsing operation"}, 404

        transaction_manager = TransactionManager(operations=operations)
        transaction_results = transaction_manager.execute()

        # if operation.type == HardDeleteOperation:
        #     if TransactionsPost(operation=operation).apply_operation():
        #         return {}, 201

        return_body = format_operation_list_results(operations=transaction_results)

        return return_body, 201


