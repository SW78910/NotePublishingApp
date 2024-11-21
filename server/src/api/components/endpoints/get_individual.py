"""This file is responsible for getting an individual component."""
from flask.views import MethodView, request
from pydantic import ValidationError
import logging

from data_layer.transactions.operations import parse_get_operation
from api.global_schemas.token_headers_schema import TokenHeadersSchema
from errors.api_error_handling import handle_server_errors
from auth.users.jwt_manager import JwTManager
from data_layer.models.helper_functions.components.core_models.base_dal import BaseComponentsDAL
from data_layer.transactions.operations import GetIndividualOperation


class GetIndividual(MethodView):
    @handle_server_errors
    def get(self):
        """
        Gets an individual component - either deleted or active.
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
        if not isinstance(operation, GetIndividualOperation):
            return {"Error": "Incoming data not of get_deleted operation type"}, 404

        db = BaseComponentsDAL(model=operation.table)
        if operation.conditions is None:
            operation.conditions = []
        operation.conditions.append(("user_id", operation.user_id))
        operation.conditions.append(("uuid", operation.uuid))

        record_map = db.get_one_by_conditions(conditions=operation.conditions)
        record_map_json = record_map.schema.model_dump(mode="json")
        return_body = {
            "uuid": record_map.schema.uuid,
            "table": record_map.model.to_str(),
            "record": record_map_json
        }

        return return_body, 200
