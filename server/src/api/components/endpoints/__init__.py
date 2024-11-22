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
    from api.components.endpoints.get_deleted_in_space import GetDeletedInSpace
    from api.components.endpoints.get_deleted_spaces import GetDeletedSpaces

    return [
        (GetRecursive, "/v1/components/recursive/get", "GetRecursive"),
        (GetIndividual, "/v1/components/individual/get", "GetIndividual"),
        (GetDeletedInSpace, "/v1/components/deleted/get/in-space", "GetDeletedInSpace"),
        (GetDeletedSpaces, "/v1/components/deleted/get/spaces", "GetDeletedSpaces"),
        (TransactionPost, "/v1/components/transactions/post", "TransactionPost")
    ]
