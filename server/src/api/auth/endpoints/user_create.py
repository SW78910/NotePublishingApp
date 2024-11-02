"""This file is responsible for creating users."""
from flask.views import MethodView, request
from pydantic import ValidationError
import logging

from api.auth.schemas.user_create_schema import UserCreateSchema
from data_layer.database import dal
from data_layer.models.helper_functions.users.user_actions import UserActions
from data_layer.schemas.users.user_schemas import UserCreate
from api.errors.error_handling import handle_server_errors
from auth.emails.confirmation import ConfirmationEmail
from auth.emails.utils import is_email_rate_limited, is_in_production

from data_layer.schemas.components.models.model_schema_mapping import CreateSiteSchema
from data_layer.schemas.components.properties.rich_text import RichTextTypeEnum
from data_layer.schemas.components.properties.site_properties import SiteProperties
from data_layer.models.model_definition.site import Site
from data_layer.models.helper_functions.components.core_models.base_dal import BaseComponentsDAL
from data_layer.models.helper_functions.components.core_models.model_mapping import ModelType
from data_layer.record_map.record_map import RecordMap


class UserCreatePost(MethodView):
    """
    This class is responsible for managing user creation.
    """

    @handle_server_errors
    def post(self):
        """
        Creates a user.

        Returns:
            (Dict, int): a response body and status code for the request
        """
        data = request.json
        try:
            schema = UserCreateSchema(**data)
        except ValidationError:
            return {}, 404

        new_user = UserCreate.model_validate({
            "name": schema.name,
            "email": schema.email,
            "password": schema.password
        })

        shared_session = dal.session()

        try:
            user_actions = UserActions(session=shared_session)

            try:
                new_user = user_actions.create(new_user=new_user, commit=False)
            except ValueError as e:
                return {"Error": f"{e}"}, 500

            new_user_site_properties_dict = {
                "title": {
                    "rich_text": {
                        "rich_text_type": RichTextTypeEnum.TEXT_TYPE,
                        "text": {
                            "content": f"{new_user.name.capitalize()}'s Site",
                            "link": None
                        },
                        "annotations": {
                            "bold": False,
                            "italics": False,
                            "underline": False,
                            "text_size": 32
                        }
                    }
                },
                "bio": {
                    "rich_text": {
                        "rich_text_type": RichTextTypeEnum.TEXT_TYPE,
                        "text": {
                            "content": "",
                            "link": None
                        },
                        "annotations": {
                            "bold": False,
                            "italics": False,
                            "underline": False,
                            "text_size": 12
                        }
                    }
                }
            }
            site_properties = SiteProperties.model_validate(new_user_site_properties_dict)
            create_site_schema = CreateSiteSchema(
                user_id=new_user.id,
                properties=site_properties
            )

            base_dal = BaseComponentsDAL(model="site", session=shared_session)
            record_map = RecordMap(model=ModelType.instantiate_enum(table_type="site"))
            record_map.populate_from_schema(schema=create_site_schema, operation_type="create")
            base_dal.create(record_map=record_map)

            if is_email_rate_limited(email=schema.email) is True:
                shared_session.rollback()
                return {}, 200
            if is_in_production() is False:
                shared_session.commit()
                return {"Info": "Not rate limited"}, 200

            shared_session.commit()

            email = ConfirmationEmail(
                unique_id=new_user.uuid,
                recipient_email=new_user.email,
                name=new_user.name
            )
            email.send()

            return {
                "name": new_user.name,
                "email": new_user.email
            }, 201

        except Exception as e:
            shared_session.rollback()
            logger = logging.getLogger(__name__)
            logger.error(f"Error during user creation: {e}")
            return {"Error": str(e)}, 500
