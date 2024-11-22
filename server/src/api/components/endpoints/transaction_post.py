"""This file is responsible for apply a batch of transactions."""
from flask.views import MethodView, request
from pydantic import ValidationError
import logging

from data_layer.transactions.operations import parse_post_operation_list, IncomingTransaction
from data_layer.transactions.transaction_manager import TransactionManager
from api.global_schemas.token_headers_schema import TokenHeadersSchema
from errors.api_error_handling import handle_server_errors
from auth.users.jwt_manager import JwTManager


class TransactionPost(MethodView):
    @handle_server_errors
    def post(self):
        """
        Applies a batch of transaction. The database session is shared over the batch.
        """
        try:
            token_schema = TokenHeadersSchema(token=request.headers["token"])
        except ValidationError:
            return {}, 404

        jwt_data = JwTManager().decode(encoded_token=token_schema.token)
        if jwt_data is None:
            return {"Error": "JWT Invalid"}, 401
        user_id = jwt_data["user_id"]

        incoming_transaction = request.json

        try:
            incoming_transaction = IncomingTransaction.model_validate(incoming_transaction)
        except Exception as e:
            logging.error("Error parsing transaction: %s", str(e))
            return {"Error": "Error parsing transaction"}, 404

        try:
            transaction_dict = parse_post_operation_list(incoming_transaction=incoming_transaction, user_id=user_id)
        except Exception as e:
            logging.error("Error parsing operation: %s", str(e))
            return {"Error": "Error parsing operation"}, 404

        transaction_manager = TransactionManager(transaction_dict=transaction_dict)
        transaction_id = transaction_manager.execute()

        # Rely on error raising to skip if not txId logic
        return {"txId": transaction_id, "success": True}, 201

        # if operation.type == HardDeleteOperation:
        #     if TransactionsPost(operation=operation).apply_operation():
        #         return {}, 201
