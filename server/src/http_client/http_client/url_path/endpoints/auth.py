"""
This file defines the endpoints for the endpoints server.
"""
from enum import Enum


class AuthEndPoints(Enum):
    LOGIN = "v1/auth/login"
    LOGOUT = "v1/auth/logout"
    CALLBACK = "v1/auth/callback"
    # RESET = "v1/auth/reset"
    # REQUEST_PASSWORD_RESET = "v1/auth/request/reset"
    # USER_CREATE = "v1/user/create"
    # USER_CONFIRM_TOKEN = "v1/user/confirm/<token>"
    # USER_GET = "v1/user/get/individual"
    # USER_DELETE = "v1/user/delete"

    def __str__(self) -> str:
        return self.value

    def __repr__(self) -> str:
        return self.__str__()
