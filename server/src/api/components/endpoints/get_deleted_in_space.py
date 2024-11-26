"""This file is responsible for getting all soft deleted components for a user - their trash."""
from flask.views import MethodView, request
from pydantic import ValidationError
import logging

from data_layer.transactions.operations import parse_get_operation
from api.global_schemas.token_headers_schema import TokenHeadersSchema
from errors.api_error_handling import handle_server_errors
from auth.users.jwt_manager import JwTManager
from data_layer.models.helper_functions.components.core_models.base_dal import BaseComponentsDAL
from data_layer.models.helper_functions.components.core_models.model_mapping import ModelType
from data_layer.transactions.operations import GetDeletedInSpaceOperation


class GetDeletedInSpace(MethodView):

    @handle_server_errors
    def get(self):
        """
        This endpoint gets all soft deleted spaces, pages and card for a user. This essentially gets the trash
        for a user.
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
        if not isinstance(operation, GetDeletedInSpaceOperation):
            return {"Error": "Incoming data not of get_deleted_in_space operation type"}, 404

        db = BaseComponentsDAL(model="page")
        pages = db.get_trash_in_space(user_id=user_id, space_uuid=operation.space_uuid)
        db.model = ModelType.CARD
        cards = db.get_trash_in_space(user_id=user_id, space_uuid=operation.space_uuid)

        trash_items = pages + cards
        return_list = []
        for table, parent_title, trash_item in trash_items:
            return_list.append({"uuid": trash_item.schema.uuid,
                                "table": table,
                                "parent_title": parent_title,
                                "record": trash_item.schema.model_dump(mode="json")})

        sorted_trash = sorted(return_list, key=lambda item: item["record"]["deleted_at"], reverse=True)

        return sorted_trash, 200


