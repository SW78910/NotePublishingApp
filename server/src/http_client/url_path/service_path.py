"""
This file defines the ServicePath enum for http paths.
"""
from enum import Enum
from config import Config
from app import app


class ServicePath(Enum):
    """
    Enum for the service path of the url

    Attributes:
        AUTH(str): endpoints service path
    """
    CORE = "CORE_URL"

    def __str__(self) -> str:
        return app.config[self.value]

    def __repr__(self) -> str:
        return self.__str__()
