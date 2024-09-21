from sqlalchemy.orm import Session
from data_layer.schemas.users.user_schemas import UserCreate, UserRead, UserUpdate
from data_layer.models.helper_functions.users.utils import UserTransactionMixin
from data_layer.models.model_definition.user import User


class UserActions(UserTransactionMixin):
        def __init__(self, session: Session):
            self.session = session

        def create(self, new_user: UserCreate) -> UserCreate:
            model_instance = User(**new_user.model_dump())
            self.session.add(model_instance)
            self.commit_or_rollback()
            return new_user

