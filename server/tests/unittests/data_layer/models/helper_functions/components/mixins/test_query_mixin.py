import unittest
from unittest.mock import patch, MagicMock
from data_layer.models.helper_functions.components.mixins.query_mixin import QueryMixin


class TestQueryMixin(unittest.TestCase):
    def setUp(self):
        self.query_mixin = QueryMixin()
        self.query_mixin.session = MagicMock()
        self.query_mixin.model = MagicMock()
        self.query_mixin.model.value.__name__ = "TestModel"

    def test_desired_fields_error_handling(self):
        # Test missing children with recursive=True
        with self.assertRaises(ValueError) as context:
            self.query_mixin.desired_fields_error_handling(["uuid", "user_id"], recursive=True)
        self.assertIn("Missing children in desired fields", str(context.exception))

        # Test missing uuid
        with self.assertRaises(ValueError) as context:
            self.query_mixin.desired_fields_error_handling(["user_id"])
        self.assertIn("Missing uuid in desired fields", str(context.exception))

        # Test presence of id
        with self.assertRaises(ValueError) as context:
            self.query_mixin.desired_fields_error_handling(["uuid", "user_id", "id"])
        self.assertIn("ID not retrievable in desired fields", str(context.exception))

        # Test missing user_id
        with self.assertRaises(ValueError) as context:
            self.query_mixin.desired_fields_error_handling(["uuid"])
        self.assertIn("Missing user_id in desired fields", str(context.exception))

        # Test valid input
        try:
            self.query_mixin.desired_fields_error_handling(["user_id", "uuid"])
        except ValueError:
            self.fail("desired_fields_error_handling raised ValueError unexpectedly")

    @patch('data_layer.models.helper_functions.components.mixins.query_mixin.load_only')
    def test_filter_one_by_conditions(self, mock_load_only):
        # Setup mock query
        mock_query = MagicMock()
        self.query_mixin.session.query.return_value = mock_query

        # Mock model
        mock_model = MagicMock()
        mock_model.value = MagicMock()
        self.query_mixin.model = mock_model

        # Define method arguments
        conditions = [("field1", "value1"), ("field2", "value2")]
        desired_fields = ["field1", "field2"]

        # Define return values
        mock_load_only.return_value = "mocked_load_only_result"
        mock_query.filter.return_value = mock_query
        mock_query.options.return_value = mock_query

        # Call method
        result = self.query_mixin.filter_one_by_conditions(conditions, desired_fields)

        # Assertions
        self.query_mixin.session.query.assert_called_once_with(mock_model.value)
        mock_load_only.assert_called_once_with(*desired_fields)
        self.assertEqual(mock_query.filter.call_count, len(conditions))
        mock_query.options.assert_called_once_with("mocked_load_only_result")
        mock_query.one.assert_called_once()

        # Redefine without desired fields
        desired_fields = []
        mock_load_only.reset_mock()
        mock_query.reset_mock()
        result = self.query_mixin.filter_one_by_conditions(conditions, desired_fields)

        # Assertions
        mock_load_only.assert_not_called()
        mock_query.options.assert_not_called()
        self.assertEqual(mock_query.filter.call_count, len(conditions))
        mock_query.one.assert_called_once()

    def test_missing_checks(self):
        # Mock session query
        mock_return_from_query = MagicMock()
        self.query_mixin.session.query.return_value.filter_by.return_value = mock_return_from_query

        # Test when instance is not found
        mock_return_from_query.first.return_value = None
        with self.assertRaises(ValueError) as context:
            self.query_mixin.missing_checks(1, "test-uuid")
        self.assertIn("No TestModel instance found with uuid test-uuid", str(context.exception))

        # Test when instance is found but doesn't belong to user
        mock_instance = MagicMock()
        mock_instance.user_id = 2
        mock_instance.deleted = False
        mock_return_from_query.first.return_value = mock_instance
        with self.assertRaises(ValueError) as context:
            self.query_mixin.missing_checks(1, "test-uuid")
        self.assertIn("TestModel instance with uuid test-uuid doesn't belong to user 1", str(context.exception))

        # Test when instance is found, belongs to user, but is deleted
        mock_instance.user_id = 1
        mock_instance.deleted = True
        with self.assertRaises(ValueError) as context:
            self.query_mixin.missing_checks(1, "test-uuid")
        self.assertIn("TestModel instance with uuid test-uuid is marked as deleted", str(context.exception))

        # Test when instance is found, belongs to user, not deleted, but still fails
        mock_instance.deleted = False
        with self.assertRaises(ValueError) as context:
            self.query_mixin.missing_checks(1, "test-uuid")
        self.assertIn(
            "TestModel instance with uuid test-uuid is found, not deleted, belongs to user, but is still failing tests",
            str(context.exception))


if __name__ == '__main__':
    unittest.main()
