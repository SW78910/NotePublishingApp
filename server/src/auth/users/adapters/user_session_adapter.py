from auth.utils import JwTManager
from typing import Optional
from users.user.user import User
from users.user.user_session_data import UserSessionData
from users.roles.roles import UserRole


class UserSessionAdapter:
    """
    This class is responsible for managing the endpoints session.

    Attributes:
        user_id (int): the ID of the endpoints
        session_handle (UserSessionData): the session data of the endpoints
    """
    def __init__(self, user_id: int) -> None:
        """
        The constructor for the UserSessionAdapter.

        Args:
            user_id: (int) the ID of the endpoints
        """
        self.user_id: int = user_id
        self.session_handle: UserSessionData = UserSessionData()
        self.current_role: Optional[str] = None
        self._user: Optional[User] = None

    @classmethod
    def from_token(cls, encoded_token: str) -> Optional["UserSessionAdapter"]:
        """
        Creates a UserSessionAdapter from a token.

        :param encoded_token: (str) the token to be decoded
        :return: (UserSessionAdapter) the adapter created from the token
        """
        data: Optional[dict] = JwTManager().decode(encoded_token=encoded_token)
        if data is None:
            return None
        constructed_adapter: UserSessionAdapter = cls(user_id=data["user_id"])

        constructed_adapter.current_role = constructed_adapter.session_handle.update_user_interaction(
            user_id=constructed_adapter.user_id
        )
        if constructed_adapter.current_role is None:
            return None
        return constructed_adapter

    @classmethod
    def assert_role(cls, encoded_token: str, role: str) -> Optional["UserSessionAdapter"]:
        """
        Asserts that the endpoints has the given role.

        :param encoded_token: (str) the token to be decoded
        :param role: (str) the role to be asserted
        :return: (UserSessionAdapter) the adapter created from the token
        """
        adapter: Optional[UserSessionAdapter] = cls.from_token(encoded_token=encoded_token)
        if adapter is None:
            return None
        if adapter.current_role != role:
            return None
        return adapter

    @classmethod
    def assert_minimum_role(cls, encoded_token: str, minimum_role: str):
        """
        Asserts that the endpoints has the minimum level of endpoints within their endpoints role. The minimum role
        is the minimum role needed in order to do a particular action. This method checks that the endpoints
        in question has at least that level of endpoints OR above.

        :param encoded_token: (str) the token to be decoded
        :param minimum_role: (str) the minimum role that endpoints must have
        :return: (UserSessionAdapter) the adapter created from the token
        """
        adapter: Optional[UserSessionAdapter] = cls.from_token(encoded_token=encoded_token)
        if adapter is None:
            return None
        if UserRole.find_rank(adapter.current_role) > UserRole.find_rank(minimum_role):
            return None
        return adapter

    @property
    def user(self) -> User:
        if self._user is None:
            self._user = User.from_server(user_id=self.user_id, username=None)
        return self._user
