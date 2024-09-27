"""This file is responsible for a endpoints requesting to reset their password."""
from flask.views import MethodView, request
import uuid
from pydantic import ValidationError

from data_layer.transactions.operations import parse_operation
from api.global_schemas.token_headers_schema import TokenHeadersSchema
from api.errors.error_handling import handle_server_errors
from auth.users.jwt_manager import JwTManager
from data_layer.models.helper_functions.components.base_dal import BaseComponentsDAL
from data_layer.database import dal
from data_layer.record_map.record_map_tree import RecordMapTree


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

        db = BaseComponentsDAL(session=dal.session(), model=operation.table)

        record_map_tree = db.recursively_build_tree(user_id=operation.user_id,
                                                    uuid=operation.uuid,
                                                    conditions=operation.conditions,
                                                    check_deleted=operation.check_deleted,
                                                    break_point=operation.break_point)
        return_body = record_map_tree.traverse_to_dict()

        return return_body, 200


