"""
This file defines the endpoints for the endpoints server.
"""
from enum import Enum


class CoreEndPoints(Enum):
    CREATE = "v1/core/create"
    UPDATE = "v1/core/update"
    RECURSIVE_GET = "v1/core/get/recursive"
    GET_INDIVIDUAL = "v1/core/get/individual"
    GET_SITE_FOR_USER = "v1/core/get/site/<user_id>"
    HARD_DELETE = "v1/core/delete"

    def __str__(self) -> str:
        return self.value

    def __repr__(self) -> str:
        return self.__str__()
