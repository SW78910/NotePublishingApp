"""This is the factory for all views"""
from typing import List, Tuple, Type

from flask.views import MethodView


def get_all_views() -> List[Tuple[Type[MethodView], str, str]]:
    """
    Packages the patient action data to construct patient views.

    :return: (List[Tuple[Any, str, str]]) list of all the views to be constructed
    """
    from api.auth.endpoints import get_auth_views
    from api.institutions.endpoints import get_institution_views
    from api.users.endpoints import get_user_views
    from api.departments.endpoints import get_department_views
    from api.teams.endpoints import get_team_views
    from api.team_members.endpoints import get_team_members_views
    from api.access.endpoints import get_access_views
    from api.contacts.endpoints import get_contact_views

    buffer: List[Tuple[Type[MethodView], str, str]] = []
    buffer += get_auth_views()
    buffer += get_institution_views()
    buffer += get_user_views()
    buffer += get_department_views()
    buffer += get_team_views()
    buffer += get_team_members_views()
    buffer += get_access_views()
    buffer += get_contact_views()

    return buffer
