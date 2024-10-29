"""This file is responsible for a endpoints requesting to reset their password."""
from flask.views import MethodView, request
from pydantic import ValidationError
import logging

from data_layer.transactions.operations import parse_get_operation
from api.global_schemas.token_headers_schema import TokenHeadersSchema
from api.errors.error_handling import handle_server_errors
from auth.users.jwt_manager import JwTManager
from data_layer.models.helper_functions.components.core_models.base_dal import BaseComponentsDAL
from data_layer.models.helper_functions.components.core_models.model_mapping import ModelType
from data_layer.transactions.operations import GetDeletedOperation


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
            operation = parse_get_operation(data)
        except Exception as e:
            logging.error("Error parsing operation: %s", str(e))
            return {"Error": "Error parsing operation"}, 404
        if not isinstance(operation, GetDeletedOperation):
            return {"Error": "Incoming data not of get_deleted operation type"}, 404

        conditions = [("deleted", True), ("deleted_by_parent", False), ("user_id", user_id)]
        db = BaseComponentsDAL(model="space")
        spaces = db.get_all_by_conditions(conditions=conditions)
        db.model = ModelType.PAGE
        pages = db.get_all_by_conditions(conditions=conditions)
        db.model = ModelType.CARD
        cards = db.get_all_by_conditions(conditions=conditions)

        trash_items = spaces + pages + cards
        filtered_trash_items = []
        for item_record_map in trash_items:
            parent_model = item_record_map.model.get_parent_model()
            db.model = parent_model
            conditions = [("uuid", item_record_map.schema.parent_uuid), ("user_id", user_id)]
            parent_record_map = db.get_one_by_conditions(conditions=conditions)

            # Now we remove any items with a deleted parent from the trash list - meaning when we have separate deletion
            # transactions in the same hierarchy only the highest level one is shown in the trash
            if not parent_record_map.schema.deleted:
                if parent_model == ModelType.SITE:
                    parent_title = parent_record_map.schema.properties.title.rich_text.text.content
                else:
                    parent_title = parent_record_map.schema.properties.rich_text.text.content
                filtered_trash_items.append({"parent_title": parent_title,
                                             "trash_item": item_record_map.schema.model_dump(mode="json")})

        # We sort the trash from most recent to earliest
        sorted_trash = sorted(filtered_trash_items, key=lambda item: item["trash_item"]["deleted_at"], reverse=True)

        return sorted_trash, 200


