"""
This file defines the endpoints for the endpoints server.
"""
from enum import Enum


class AuthEndPoints(Enum):
    LOGIN = "v1/auth/login"
    RESET_PASSWORD = "v1/auth/password/reset"
    REQUEST_PASSWORD_RESET = "v1/auth/password/request/reset"
    USER_CREATE = "v1/user/create"
    USER_CONFIRMATION = "v1/user/confirm/<token>"
    USER_GET_INDIVIDUAL = "v1/user/get/individual"
    USER_SOFT_DELETE = "v1/user/soft/delete"
    USER_HARD_DELETE = "v1/user/hard/delete"

    def __str__(self) -> str:
        return self.value

    def __repr__(self) -> str:
        return self.__str__()
