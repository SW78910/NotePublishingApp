import unittest
from unittest.mock import patch, MagicMock
from data_layer.models.helper_functions.components.mixins.query_mixin import QueryMixin


class TestQueryMixin(unittest.TestCase):
    def setUp(self):
        self.query_mixin = QueryMixin()
        self.query_mixin.session = MagicMock()
        self.query_mixin.model = MagicMock()
        self.query_mixin.model.value.__name__ = "TestModel"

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

    # @patch('models.helper_functions.mixins.query_mixin.load_only')
    # def test_get_related(self, mock_load_only):
    #     # Set up mock objects
    #     mock_query = MagicMock()
    #     self.query_mixin.session.query.return_value = mock_query
    #
    #     mock_model = MagicMock()
    #     mock_model.value = MagicMock()
    #     self.query_mixin.model = mock_model
    #
    #     related_model = MagicMock()
    #     related_model.value = MagicMock()
    #
    #     # Test parameters
    #     related_field = "related_field"
    #     related_value = "related_value"
    #     conditions = [("field1", "value1"), ("field2", "value2")]
    #     desired_fields = ["field1", "field2"]
    #
    #     # Configure mocks
    #     mock_query.join.return_value = mock_query
    #     mock_query.filter.return_value = mock_query
    #     mock_query.options.return_value = mock_query
    #     mock_load_only.return_value = "mocked_load_only_result"
    #
    #     # Call the method
    #     result = self.query_mixin.get_related(related_model, related_field, related_value, conditions, desired_fields)
    #
    #     # Assertions
    #     self.query_mixin.session.query.assert_called_once_with(self.query_mixin.model.value)
    #     mock_query.join.assert_called_once_with(related_model.value)
    #
    #     # Check filter calls
    #     self.assertEqual(mock_query.filter.call_count, len(conditions) + 1)  # +1 for the related field filter
    #     mock_query.filter.assert_any_call(getattr(related_model.value, related_field) == related_value)
    #     for field, value in conditions:
    #         mock_query.filter.assert_any_call(getattr(self.query_mixin.model.value, field) == value)
    #
    #     mock_load_only.assert_called_once_with(*desired_fields)
    #     mock_query.options.assert_called_once_with("mocked_load_only_result")
    #     mock_query.all.assert_called_once()
    #
    #     # Test with empty desired_fields
    #     mock_query.reset_mock()
    #     mock_load_only.reset_mock()
    #     result = self.query_mixin.get_related(related_model, related_field, related_value, conditions, [])
    #     mock_load_only.assert_not_called()
    #     mock_query.options.assert_not_called()
    #     mock_query.all.assert_called_once()

    def test_check_deleted_missing_instance_exists(self):
        mock_instance = MagicMock()
        self.query_mixin.session.query().filter_by().first.return_value = mock_instance

        with self.assertRaises(ValueError) as context:
            self.query_mixin.check_deleted_missing("test-uuid")

        self.assertIn("is marked as deleted", str(context.exception))

    def test_check_deleted_missing_instance_not_found(self):
        self.query_mixin.session.query().filter_by().first.return_value = None

        with self.assertRaises(ValueError) as context:
            self.query_mixin.check_deleted_missing("test-uuid")

        self.assertIn("No TestModel found", str(context.exception))


if __name__ == '__main__':
    unittest.main()
