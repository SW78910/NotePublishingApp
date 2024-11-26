"""This file is responsible for getting all components for a user for some given conditions"""
from flask.views import MethodView, request
from pydantic import ValidationError
import logging

from data_layer.transactions.operations import parse_get_operation
from api.global_schemas.token_headers_schema import TokenHeadersSchema
from errors.api_error_handling import handle_server_errors
from auth.users.jwt_manager import JwTManager
from data_layer.models.helper_functions.components.core_models.base_dal import BaseComponentsDAL
from data_layer.transactions.operations import GetAllConditionsOperation


class GetAllConditions(MethodView):

    @handle_server_errors
    def get(self):
        """
        This endpoint gets all components for a user given some conditions.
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

        try:
            operation = parse_get_operation(data)
            operation.conditions.append(("user_id", user_id))
        except Exception as e:
            logging.error("Error parsing operation: %s", str(e))
            return {"Error": "Error parsing operation"}, 404
        if not isinstance(operation, GetAllConditionsOperation):
            return {"Error": "Incoming data not of get_all_conditions operation type"}, 404

        db = BaseComponentsDAL(model=operation.table)
        result_record_maps = db.get_all_by_conditions(conditions=operation.conditions)

        return_list = []
        for record_map in result_record_maps:
            return_list.append({
                "uuid": record_map.schema.uuid,
                "table": operation.table,
                "record": record_map.schema.model_dump(mode="json")
            })

        return return_list, 200


