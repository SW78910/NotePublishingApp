"""This file is responsible for a endpoints requesting to reset their password."""
from flask.views import MethodView, request
import uuid
from pydantic import ValidationError

from data_layer.transactions.operations import parse_operation
from api.global_schemas.token_headers_schema import TokenHeadersSchema
from api.errors.error_handling import handle_server_errors
from auth.users.jwt_manager import JwTManager
from data_layer.models.helper_functions.components.recursive_operations.recursive_operations import RecursiveOperations


class GetRecursive(MethodView):
    @handle_server_errors
    def get(self):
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

        db = RecursiveOperations(model=operation.table, operation_type="get_recursive",
                                 user_id=operation.user_id, conditions=operation.conditions,
                                 break_point=operation.break_point)

        record_map_tree = db.recursively_build_tree(uuid=operation.uuid)
        return_body = record_map_tree.traverse_to_dict()

        return return_body, 200


