import unittest
from unittest.mock import MagicMock
from sqlalchemy.exc import SQLAlchemyError
from data_layer.models.helper_functions.users.utils import UserTransactionMixin 


class TestUserTransactionMixin(unittest.TestCase):

    def setUp(self):
        # Setup mock session and instance
        self.mock_session = MagicMock()
        self.mixin = UserTransactionMixin()
        self.mixin.session = self.mock_session

    def test_commit_success(self):
        # Test that commit is called successfully
        self.mixin.commit_or_rollback()
        self.mock_session.commit.assert_called_once()
        self.mock_session.rollback.assert_not_called()

    def test_commit_failure_triggers_rollback(self):
        # Simulate commit failure
        self.mock_session.commit.side_effect = SQLAlchemyError("Commit failed")

        with self.assertRaises(ValueError, msg="Database error: Commit failed"):
            self.mixin.commit_or_rollback()

        self.mock_session.commit.assert_called_once()
        self.mock_session.rollback.assert_called_once()


if __name__ == '__main__':
    unittest.main()
