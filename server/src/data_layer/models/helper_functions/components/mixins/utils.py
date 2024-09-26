from typing import List, Any, Tuple, Optional


def set_core_conditions(user_id: int, uuid: str, check_deleted: bool, conditions: Optional[List[Tuple[str, Any]]] = None) \
        -> List[Tuple[str, Any]]:
    if conditions is None:
        conditions = []

    if not any(field == "uuid" for field, value in conditions):
        conditions.append(("uuid", uuid))

    if not any(field == "user_id" for field, value in conditions):
        conditions.append(("user_id", user_id))

    if check_deleted is False:
        conditions.append(("deleted", False))

    return conditions
