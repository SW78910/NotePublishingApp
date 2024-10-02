from sqlalchemy.orm import Session
from data_layer.schemas.users.user_schemas import UserCreate, UserRead, UserUpdate
from data_layer.models.helper_functions.users.utils import UserTransactionMixin
from data_layer.models.model_definition.user import User
from sqlalchemy import update, and_


class UserActions(UserTransactionMixin):
        def __init__(self, session: Session):
            self.session = session

        def create(self, new_user: UserCreate) -> UserRead:
            model_instance = User(**new_user.model_dump())
            self.session.add(model_instance)
            self.session.refresh(model_instance)
            self.commit_or_rollback()
            return self.get(email=new_user.email)

        def get(self, include_password: bool = False, user_id: int = None, uuid: str = None, email: str = None) -> UserRead:
            if user_id is None and uuid is None and email is None:
                raise ValueError("Please provide either id, uuid or email to get a user.")

            user = None
            if user_id:
                user = self.session.query(User).filter(User.id == id).one()
            elif uuid:
                user = self.session.query(User).filter(User.uuid == uuid).one()
            elif email:
                user = self.session.query(User).filter(User.email == email).one()

            context = {"include_password": include_password}

            user_schema = UserRead.model_validate(user.__dict__, context=context)

            return user_schema

        def update(self, user_update: UserUpdate) -> UserRead:
            user_id = user_update.user_id
            update_data = user_update.model_dump(exclude={'user_id'}, exclude_none=True)
            result = self.session.execute(
                update(User)
                .where(User.id == user_id)
                .values(**update_data)
            )
            if result.rowcount == 0:
                raise ValueError("Update Error: No rows updated.")
            elif result.rowcount > 1:
                raise ValueError(f"Multiple records updated: {result.rowcount}")

            self.commit_or_rollback()

            return self.get(user_id=user_id)

        def delete(self, user_id: int) -> bool:
            instance = self.session.query(User).filter_by(user_id=user_id).first()
            if instance:
                if instance.deleted is False:
                    raise ValueError(f"User: {user_id} isn't deleted. Soft delete before hard deleting.")
                self.session.delete(instance)
                self.commit_or_rollback()
            else:
                raise ValueError(f"No user found with user_id: {user_id}")
            return True
















