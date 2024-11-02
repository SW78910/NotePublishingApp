"""This file is responsible for a endpoints requesting to reset their password."""
from flask.views import MethodView, request
from flask import Response
import json
from pydantic import ValidationError
import logging

from data_layer.transactions.operations import parse_get_operation
from api.global_schemas.token_headers_schema import TokenHeadersSchema
from api.errors.error_handling import handle_server_errors
from auth.users.jwt_manager import JwTManager
from data_layer.models.helper_functions.components.recursive_operations.recursive_operations import RecursiveOperations
from data_layer.transactions.operations import GetRecursiveOperation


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
        if jwt_data is None:
            return {"Error": "JWT Invalid"}, 401
        user_id = jwt_data["user_id"]

        data = request.json
        data["user_id"] = user_id

        try:
            operation = parse_get_operation(data)
        except Exception as e:
            logging.error("Error parsing operation: %s", str(e))
            return {"Error": "Error parsing operation"}, 404
        if not isinstance(operation, GetRecursiveOperation):
            return {"Error": "Incoming data not of get_deleted operation type"}, 404

        db = RecursiveOperations(model=operation.start_point, operation_type="get_recursive",
                                 user_id=operation.user_id, break_point=operation.break_point)
        record_map_tree = db.recursively_build_tree(uuid=operation.uuid)
        return_body = record_map_tree.traverse_to_flat_dict()

        # # Serialize the dictionary to JSON
        # json_response = json.dumps(return_body, ensure_ascii=False)
        #
        # # Return the serialized JSON with the correct content type
        # return Response(json_response, status=200, mimetype='application/json')
        return return_body, 200
