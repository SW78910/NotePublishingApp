from server.tests.unittests.base_test import BaseTestCase
import unittest
from unittest.mock import MagicMock
from sqlalchemy.exc import SQLAlchemyError
from data_layer.models.helper_functions.components.mixins.transaction_mixin import TransactionMixin  # Replace with actual import path


class TestTransactionMixin(BaseTestCase):
    def setUp(self):
        self.mixin = TransactionMixin()
        self.mixin.session = MagicMock()

    def test_commit_success(self):
        self.mixin.commit_or_rollback()
        self.mixin.session.commit.assert_called_once()
        self.mixin.session.rollback.assert_not_called()

    def test_commit_failure(self):
        self.mixin.session.commit.side_effect = SQLAlchemyError("Test error")

        with self.assertRaises(ValueError) as context:
            self.mixin.commit_or_rollback()

        self.assertIn("Database error: Test error", str(context.exception))
        self.mixin.session.commit.assert_called_once()
        self.mixin.session.rollback.assert_called_once()


if __name__ == '__main__':
    unittest.main()
