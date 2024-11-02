from sqlalchemy.orm import Session
from data_layer.schemas.users.user_schemas import UserCreate, UserRead, UserUpdate
from data_layer.models.helper_functions.users.utils import UserTransactionMixin
from data_layer.models.model_definition.user import User
from sqlalchemy import update, and_


class UserActions(UserTransactionMixin):
        def __init__(self, session: Session):
            self.session = session

        def create(self, new_user: UserCreate, commit: bool = True) -> UserRead:
            existing_user = self.session.query(User).filter_by(email=new_user.email).first()
            if existing_user:
                raise ValueError("User with this email already exists.")

            model_instance = User(**new_user.model_dump())
            self.session.add(model_instance)
            if commit:
                self.commit_or_rollback()
            return self.get(email=new_user.email)

        def get(self, include_password: bool = False, user_id: int = None, uuid: str = None, email: str = None) -> UserRead:
            if user_id is None and uuid is None and email is None:
                raise ValueError("Please provide either id, uuid or email to get a user.")

            user = None
            try:
                if user_id:
                    user = self.session.query(User).filter(User.id == user_id).one()
                    self.session.refresh(user)
                elif uuid:
                    user = self.session.query(User).filter(User.uuid == uuid).one()
                    self.session.refresh(user)
                elif email:
                    user = self.session.query(User).filter(User.email == email).one()
                    self.session.refresh(user)
            except Exception as e:
                raise ValueError(f"User not found - {e}")

            context = {"include_password": include_password}
            user_schema = UserRead.model_validate(user, context=context)

            return user_schema

        def update(self, user_update: UserUpdate) -> bool:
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

            return True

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

