"""This class handles user database operations."""
from sqlalchemy.orm import Session
from data_layer.schemas.users.user_schemas import UserCreate, UserRead, UserUpdate
from data_layer.models.helper_functions.users.utils import UserTransactionMixin
from data_layer.models.model_definition.user import User
from sqlalchemy import update, and_


class UserActions(UserTransactionMixin):
    """
    This class handles user operations. Inherits the UserTransactionMixin, allowing us to use those methods within the
    UserActions class.
    """
    def __init__(self, session: Session):
        """
        The constructor method for the class.
        """
        self.session = session

    def create(self, new_user: UserCreate, commit: bool = True) -> UserRead:
        """
        Here we create a user. We first check if the user exists, and if not create the user. We commit unless the
        commit bool is passed in as False.
        """
        existing_user = self.session.query(User).filter_by(email=new_user.email).first()
        if existing_user:
            raise ValueError("User with this email already exists.")

        model_instance = User(**new_user.model_dump())
        self.session.add(model_instance)
        if commit:
            self.commit_or_rollback()
        return self.get(email=new_user.email)

    def get(self, include_password: bool = False, user_id: int = None, uuid: str = None, email: str = None) -> UserRead:
        """
        This method gets a user. We can get by either the user_id, uuid or email of the user. Only one is needed. The
        include_password flag tells us whether to include the user's password in the get schema returned by the method.
        """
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
        """
        This method updates a user. We pass in the update schema and update the fields within it. We use exclude_none
        and exclude 'id' so that the None values in the schema don't update the database, and we don't update id.
        """
        user_id = user_update.id
        update_data = user_update.model_dump(exclude={'id'}, exclude_none=True)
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

    def hard_delete(self, user_id: int) -> bool:
        """
        This method hard deletes a user. We don't check if they're soft deleted as that functionality isn't for MVP.
        """
        instance = self.session.query(User).filter(User.id == user_id).one()
        if instance:
            # if instance.deleted is False:
            #     raise ValueError(f"User: {user_id} isn't deleted. Soft delete before hard deleting.")
            self.session.delete(instance)
            self.commit_or_rollback()
        else:
            raise ValueError(f"No user found with user_id: {user_id}")
        return True

