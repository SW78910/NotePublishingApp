"""This module is around defining the API endpoints of authentication"""
from typing import List, Tuple, Type

from flask.views import MethodView


def get_auth_views() -> List[Tuple[Type[MethodView], str, str]]:
    """
    Packages the game session data to construct data.

    :return: (List[Tuple[Any, str, str]]) templates for the endpoints factory
    """
    from api.auth.endpoints.user_create import UserCreatePost
    from api.auth.endpoints.user_confirm import UserConfirmPost
    from api.auth.endpoints.user_login import UserLoginPost
    from api.auth.endpoints.user_block import UserBlockPost
    from api.auth.endpoints.user_delete import UserDeletePost

    return [
        (UserCreatePost, "/v1/auth/register/post", "UserCreatePost"),
        (UserConfirmPost, "/v1/auth/confirm/post", "UserConfirmPost"),
        (UserLoginPost, "/v1/auth/login/get", "UserLoginPost"),
        (UserBlockPost, "/v1/auth/block/post", "UserBlockPost"),
        (UserDeletePost, "/v1/auth/delete/post", "UserDeletePost")
    ]