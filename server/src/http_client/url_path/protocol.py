"""
This file defines the Protocol enum for http paths.
"""
from enum import Enum


class Protocol(Enum):
    """
    Enum for the protocol of the url

    Attributes:
        HTTP(str): http protocol
        HTTPS(str): https protocol
    """
    HTTP = "http://"
    HTTPS = "https://"

    def __str__(self) -> str:
        return self.value

    def __repr__(self) -> str:
        return self.__str__()
