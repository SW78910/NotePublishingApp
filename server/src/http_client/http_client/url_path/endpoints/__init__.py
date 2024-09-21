"""
This file defines the ServiceEndPoint enum for http endpoints for services.
"""
from enum import Enum

from http_client.url_path.endpoints.auth import AuthEndPoints
from http_client.url_path.endpoints.email import EmailEndPoints
from http_client.url_path.endpoints.institution import InstitutionEndPoints
from http_client.url_path.endpoints.tagging import TaggingEndPoints


class ServiceEndPoint(Enum):
    AUTH = AuthEndPoints
    EMAIL = EmailEndPoints
    TAGGING = TaggingEndPoints
    INSTITUTION = InstitutionEndPoints

    def __str__(self) -> str:
        return self.value.value

    def __repr__(self) -> str:
        return self.__str__()
