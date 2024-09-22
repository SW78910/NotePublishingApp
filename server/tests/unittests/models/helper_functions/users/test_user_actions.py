import unittest
from unittest.mock import patch, MagicMock
from sqlalchemy.exc import SQLAlchemyError
from data_layer.schemas.users.user_schemas import UserCreate, UserRead, UserUpdate
from data_layer.models.model_definition.user import User
from data_layer.models.helper_functions.users.utils import UserTransactionMixin
from data_layer.models.helper_functions.users.user_actions import UserActions
from server.tests.unittests.base_test import BaseTestCase


class TestUserActions(BaseTestCase):

    def setUp(self):
        # Create a mock session and an instance of UserActions
        self.mock_session = MagicMock()
        self.user_actions = UserActions(session=self.mock_session)
        self.user_data = {
            "id": 1,
            "uuid": "123e4567-e89b-12d3-a456-426614174000",
            "email": "user@example.com",
            "confirmed": True,
            "deleted": False,
            "password": "hashed_password"
        }

    @patch.object(UserTransactionMixin, 'commit_or_rollback')
    def test_create_user(self, mock_commit):
        # Create a new user object
        new_user = UserCreate(
            uuid="123e4567-e89b-12d3-a456-426614174000",
            email="user@example.com",
            password="password123",
            confirmed=True,
            deleted=False
        )

        # Call the create method
        result = self.user_actions.create(new_user)

        # Assert that the user is added to the session and committed
        self.mock_session.add.assert_called_once()
        mock_commit.assert_called_once()
        self.assertEqual(result, new_user)

    @patch('data_layer.models.actions.UserRead.model_validate')
    def test_get_user_by_id(self, mock_model_validate):
        # Mock the user returned from the query
        self.mock_session.query().filter().one.return_value = User(**self.user_data)
        mock_model_validate.return_value = UserRead(**self.user_data)

        # Call the get method with user_id
        result = self.user_actions.get(user_id=1, include_password=True)

        # Assertions to check query execution and context passed correctly
        self.mock_session.query().filter.assert_called_once_with(User.id == 1)
        mock_model_validate.assert_called_once_with(self.user_data, context={"include_password": True})
        self.assertEqual(result.id, 1)

    def test_get_user_no_identifier_raises(self):
        # Call the get method without any identifier and expect a ValueError
        with self.assertRaises(ValueError, msg="Please provide either id, uuid or email to get a user."):
            self.user_actions.get()

    @patch.object(UserTransactionMixin, 'commit_or_rollback')
    def test_update_user(self, mock_commit):
        user_update = UserUpdate(user_id=1, email="new_email@example.com")

        # Mock session.execute() to return an object with rowcount = 1
        mock_result = MagicMock()
        mock_result.rowcount = 1
        self.mock_session.execute.return_value = mock_result

        # Mock get method to return updated user
        self.mock_session.query().filter().one.return_value = User(**self.user_data)

        # Call the update method
        updated_user = self.user_actions.update(user_update)

        # Assertions
        self.mock_session.execute.assert_called_once()
        mock_commit.assert_called_once()
        self.assertEqual(updated_user.email, "user@example.com")

    @patch.object(UserTransactionMixin, 'commit_or_rollback')
    def test_delete_user(self, mock_commit):
        # Mock user instance for deletion
        mock_user_instance = User(**self.user_data)
        self.mock_session.query().filter_by().one.return_value = mock_user_instance

        # Call the delete method
        self.user_actions.delete(user_id=1)

        # Assert deletion and commit calls
        self.mock_session.delete.assert_called_once_with(mock_user_instance)
        mock_commit.assert_called_once()

    def test_delete_user_not_found(self):
        # Mock no user found scenario
        self.mock_session.query().filter_by().one.side_effect = SQLAlchemyError("No user found")

        with self.assertRaises(ValueError, msg="No user found with user_id: 1"):
            self.user_actions.delete(user_id=1)


if __name__ == '__main__':
    unittest.main()