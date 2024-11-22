"""This module is around defining the API endpoints of authentication"""
from typing import List, Tuple, Type

from flask.views import MethodView


def get_auth_views() -> List[Tuple[Type[MethodView], str, str]]:
    """
    Creates Authentication endpoints.
    """
    from api.auth.endpoints.password_reset import PasswordResetPost
    from api.auth.endpoints.password_reset_request import PasswordResetRequestPost
    from api.auth.endpoints.refresh_token import RefreshTokenPost
    from api.auth.endpoints.user_confirm import UserConfirmPost
    from api.auth.endpoints.user_create import UserCreatePost
    from api.auth.endpoints.user_login import UserLogin
    from api.auth.endpoints.user_soft_delete import UserSoftDeletePost
    from api.auth.endpoints.user_hard_delete import UserHardDeletePost
    from api.auth.endpoints.user_update_name import UserUpdateName
    from api.auth.endpoints.get_individual_user import GetIndividualUser

    return [
        (PasswordResetPost, "/v1/auth/password/reset/post", "PasswordResetPost"),
        (PasswordResetRequestPost, "/v1/auth/password/reset/request/post", "PasswordResetRequestPost"),
        (RefreshTokenPost, "/v1/auth/token-refresh/post", "RefreshTokenPost"),
        (UserConfirmPost, "/v1/auth/confirm/post", "UserConfirmPost"),
        (UserCreatePost, "/v1/auth/create/post", "UserCreatePost"),
        (UserLogin, "/v1/auth/login/get", "UserLogin"),
        (UserSoftDeletePost, "/v1/auth/delete/soft/post", "UserSoftDeletePost"),
        (UserHardDeletePost, "/v1/auth/delete/hard/post", "UserHardDeletePost"),
        (UserUpdateName, "/v1/auth/update/name", "UserUpdateName"),
        (GetIndividualUser, "/v1/auth/user/get", "GetIndividualUser")
    ]
