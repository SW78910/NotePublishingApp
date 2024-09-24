import unittest
from collections import namedtuple
from unittest.mock import patch, MagicMock
from sqlalchemy.exc import SQLAlchemyError
from data_layer.schemas.users.user_schemas import UserCreate, UserRead, UserUpdate
from data_layer.models.model_definition.user import User
from data_layer.models.helper_functions.users.utils import UserTransactionMixin
from data_layer.models.helper_functions.users.user_actions import UserActions
from data_layer.models.helper_functions.users.user_actions import UserActions
from unittest.mock import patch, MagicMock
from data_layer.schemas.users.user_schemas import UserCreate, UserRead, UserUpdate
from data_layer.models.helper_functions.users.utils import UserTransactionMixin


class MockUser:
    def __init__(self, **kwargs):
        self.__dict__ = kwargs


class TestUserActions(unittest.TestCase):

    def setUp(self):
        self.mock_session = MagicMock()
        self.user_actions = UserActions(self.mock_session)

    def tearDown(self):
        pass

    def test__init__(self):
        test = UserActions(self.mock_session)
        self.assertEqual(self.mock_session, self.user_actions.session)

    @patch.object(UserTransactionMixin, 'commit_or_rollback')
    def test_create(self, mock_commit):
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

    @patch('data_layer.models.helper_functions.users.user_actions.UserRead')
    def test_get_by_user_id(self, user_read_mock):
        # Setup
        mock_user_instance = MockUser(name="Test User", email="test@example.com")

        # Mock the query, filter and one methods
        self.user_actions.session.query.return_value.filter.return_value.one.return_value = mock_user_instance

        # Mock the model_validate method of UserRead
        user_read_mock.model_validate.return_value = "mock_schema"

        # Call the get method
        result = self.user_actions.get(user_id=1)
        context = {"include_password": False}

        # Make assertions
        self.user_actions.session.query.assert_called_once_with(User)
        self.user_actions.session.query.return_value.filter.assert_called_once()
        self.user_actions.session.query.return_value.filter.return_value.one.assert_called_once()
        self.assertEqual(result, "mock_schema")
        user_read_mock.model_validate.assert_called_once_with({"name": "Test User", "email": "test@example.com"},
                                                              context=context)

        # Assert Call Args
        called_args = self.user_actions.session.query.return_value.filter.call_args
        actual_condition = called_args[0][0]

        expected_condition = User.id == 1
        self.assertEqual(str(actual_condition), str(expected_condition))

    @patch('data_layer.models.helper_functions.users.user_actions.UserRead')
    def test_get_by_uuid(self, user_read_mock):
        # Setup
        mock_user_instance = MockUser(name="Test User", email="test@example.com")

        # Mock the query, filter and one methods
        self.user_actions.session.query.return_value.filter.return_value.one.return_value = mock_user_instance

        # Mock the model_validate method of UserRead
        user_read_mock.model_validate.return_value = "mock_schema"

        # Call the get method
        result = self.user_actions.get(uuid="uuid")

        # Assert Call Args
        called_args = self.user_actions.session.query.return_value.filter.call_args
        actual_condition = called_args[0][0]

        expected_condition = User.uuid == "uuid"
        self.assertEqual(str(actual_condition), str(expected_condition))

    @patch('data_layer.models.helper_functions.users.user_actions.UserRead')
    def test_get_by_email(self, user_read_mock):
        # Setup
        mock_user_instance = MockUser(name="Test User", email="test@example.com")

        # Mock the query, filter and one methods
        self.user_actions.session.query.return_value.filter.return_value.one.return_value = mock_user_instance

        # Mock the model_validate method of UserRead
        user_read_mock.model_validate.return_value = "mock_schema"

        # Call the get method
        result = self.user_actions.get(email="test_email")

        # Assert Call Args
        called_args = self.user_actions.session.query.return_value.filter.call_args
        actual_condition = called_args[0][0]

        expected_condition = User.email == "test_email"
        self.assertEqual(str(actual_condition), str(expected_condition))

    @patch('data_layer.models.helper_functions.users.user_actions.UserRead')
    def test_include_password(self, user_read_mock):
        # Setup
        mock_user_instance = MockUser(name="Test User", email="test@example.com")

        # Mock the query, filter and one methods
        self.user_actions.session.query.return_value.filter.return_value.one.return_value = mock_user_instance

        # Mock the model_validate method of UserRead
        user_read_mock.model_validate.return_value = "mock_schema"

        # Call the get method
        result = self.user_actions.get(user_id=1, include_password=True)
        context = {"include_password": True}

        # Make assertions
        user_read_mock.model_validate.assert_called_once_with({"name": "Test User", "email": "test@example.com"},
                                                              context=context)

    @patch('data_layer.models.helper_functions.users.user_actions.UserRead')
    def test_no_args(self, user_read_mock):
        # Setup
        mock_user_instance = MockUser(name="Test User", email="test@example.com")

        # Mock the query, filter and one methods
        self.user_actions.session.query.return_value.filter.return_value.one.return_value = mock_user_instance

        # Mock the model_validate method of UserRead
        user_read_mock.model_validate.return_value = "mock_schema"

        with self.assertRaises(ValueError) as context:
            self.user_actions.get()
        self.assertEqual(str(context.exception), 'Please provide either id, uuid or email to get a user.')

    @patch('data_layer.models.helper_functions.users.user_actions.UserActions.get')
    @patch.object(UserTransactionMixin, 'commit_or_rollback')
    @patch('data_layer.models.helper_functions.users.user_actions.update')
    @patch('data_layer.models.helper_functions.users.user_actions.UserUpdate')
    def test_update_success(self, user_update_mock, mock_update, mock_commit, mock_get):
        # Setup mocks
        user_update_mock.user_id = 1
        user_update_mock.model_dump.return_value = {"email": "test_email"}
        mock_get.return_value = "mock_return"

        # Session setup
        mock_query_return = MagicMock()
        mock_query_return.rowcount = 1
        self.user_actions.session.execute.return_value = mock_query_return

        # Update User
        result = self.user_actions.update(user_update=user_update_mock)

        # Assertions
        self.assertEqual("mock_return", result)
        mock_commit.assert_called_once()
        user_update_mock.model_dump.assert_called_once_with(exclude={'user_id'}, exclude_none=True)

        mock_update.assert_called_once_with(User)
        mock_update.return_value.where.assert_called_once()
        mock_update.return_value.where.return_value.values.assert_called_once_with(email='test_email')

        # Assert call arguments for the 'where' clause
        where_call_args = mock_update.return_value.where.call_args
        actual_where_condition = where_call_args[0][0]
        expected_where_condition = (User.id == 1)
        self.assertEqual(str(actual_where_condition), str(expected_where_condition))

        # Assert call arguments for the 'values' clause
        values_call_args = mock_update.return_value.where.return_value.values.call_args
        actual_values = values_call_args[1]
        expected_values = {"email": "test_email"}
        self.assertEqual(actual_values, expected_values)

    @patch('data_layer.models.helper_functions.users.user_actions.UserActions.get')
    @patch.object(UserTransactionMixin, 'commit_or_rollback')
    @patch('data_layer.models.helper_functions.users.user_actions.update')
    @patch('data_layer.models.helper_functions.users.user_actions.UserUpdate')
    def test_update_error_handling(self, user_update_mock, mock_update, mock_commit, mock_get):
        # Setup mocks
        user_update_mock.user_id = 1
        user_update_mock.model_dump.return_value = {"email": "test_email"}
        mock_get.return_value = "mock_return"

        # Session setup
        mock_query_return = MagicMock()
        mock_query_return.rowcount = 0
        self.user_actions.session.execute.return_value = mock_query_return

        # Test rowcount 0
        with self.assertRaises(ValueError) as context:
            self.user_actions.update(user_update=user_update_mock)
        self.assertEqual(str(context.exception), 'Update Error: No rows updated.')

        # Test rowcount 2
        mock_query_return.rowcount = 2
        with self.assertRaises(ValueError) as context:
            self.user_actions.update(user_update=user_update_mock)
        self.assertEqual(str(context.exception), 'Multiple records updated: 2')

    @patch.object(UserActions, 'commit_or_rollback')
    def test_delete_success(self, mock_commit):
        # Setup the mock for a successful user query and delete
        mock_user_instance = MagicMock()
        self.mock_session.query.return_value.filter_by.return_value.first.return_value = mock_user_instance

        # Call the delete method
        self.user_actions.delete(user_id=1)

        # Assertions
        self.mock_session.query.assert_called_once_with(User)
        self.mock_session.query.return_value.filter_by.assert_called_once_with(user_id=1)
        self.mock_session.query.return_value.filter_by.return_value.first.assert_called_once()
        self.mock_session.delete.assert_called_once_with(mock_user_instance)
        mock_commit.assert_called_once()

    @patch.object(UserActions, 'commit_or_rollback')
    def test_delete_user_not_found(self, mock_commit):
        # Simulate the case where no user is found
        self.mock_session.query.return_value.filter_by.return_value.first.return_value = None

        # Call the delete method and check for ValueError
        with self.assertRaises(ValueError) as context:
            self.user_actions.delete(user_id=1)

        self.assertEqual(str(context.exception), "No user found with user_id: 1")

        # Check that commit_or_rollback was not called
        mock_commit.assert_not_called()


