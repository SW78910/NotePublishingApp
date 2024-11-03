"""This module is around defining the API endpoints of authentication"""
from typing import List, Tuple, Type

from flask.views import MethodView


def get_component_views() -> List[Tuple[Type[MethodView], str, str]]:
    """
    Packages the game session data to construct data.

    :return: (List[Tuple[Any, str, str]]) templates for the endpoints factory
    """
    from api.components.endpoints.get_recursive import GetRecursive
    from api.components.endpoints.get_individual import GetIndividual
    from api.components.endpoints.transaction_post import TransactionPost
    from api.components.endpoints.get_deleted import GetDeleted

    return [
        (GetRecursive, "/v1/components/recursive/get", "GetRecursive"),
        (GetIndividual, "/v1/components/individual/get", "GetIndividual"),
        (GetDeleted, "/v1/components/deleted/get", "GetDeleted"),
        (TransactionPost, "/v1/components/transactions/post", "TransactionPost")
    ]
