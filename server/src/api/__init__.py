"""This is the factory for all views"""
from typing import List, Tuple, Type

from flask.views import MethodView


def get_all_views() -> List[Tuple[Type[MethodView], str, str]]:
    """
    Packages the patient action data to construct patient views.

    :return: (List[Tuple[Any, str, str]]) list of all the views to be constructed
    """
    from api.auth.endpoints import get_auth_views
    from api.components.endpoints import get_component_views

    buffer: List[Tuple[Type[MethodView], str, str]] = []
    buffer += get_auth_views()
    buffer += get_component_views()

    return buffer
