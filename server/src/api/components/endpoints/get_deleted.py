"""This file is responsible for a endpoints requesting to reset their password."""
from flask.views import MethodView, request
from pydantic import ValidationError
import logging

from data_layer.transactions.operations import parse_operation
from api.global_schemas.token_headers_schema import TokenHeadersSchema
from api.errors.error_handling import handle_server_errors
from auth.users.jwt_manager import JwTManager
from data_layer.models.helper_functions.components.core_models.base_dal import BaseComponentsDAL
from data_layer.models.helper_functions.components.core_models.model_mapping import ModelType


class GetDeleted(MethodView):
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
        except Exception as e:
            logging.error("Error parsing operation: %s", str(e))
            return {"Error": "Error parsing operation"}, 404

        conditions = [("deleted", True), ("user_id", data["user_id"])]
        db = BaseComponentsDAL(model="space")
        spaces = db.get_all_by_conditions(conditions=conditions)
        db.model = ModelType.PAGE
        pages = db.get_all_by_conditions(conditions=conditions)
        db.model = ModelType.CARD
        cards = db.get_all_by_conditions(conditions=conditions)





        if operation.conditions is None:
            operation.conditions = []
        operation.conditions.append(("user_id", operation.user_id))
        operation.conditions.append(("uuid", operation.uuid))

        record_map = db.get_one_by_conditions(conditions=operation.conditions)
        return_body = record_map.schema.model_dump(mode="json")

        return return_body, 200


