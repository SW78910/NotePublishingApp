import unittest
from unittest.mock import patch, MagicMock, Mock
from data_layer.models.helper_functions.components.mixins.query_mixin import QueryMixin


class TestQueryMixin(unittest.TestCase):
    
    def setUp(self):
        self.query_mixin = QueryMixin()
        self.query_mixin.session = MagicMock()
        self.query_mixin.model = MagicMock()
        self.query_mixin.model.value.__name__ = "TestModel"
        self.query_mixin.model.value = MagicMock()
        self.query_mixin.model.value.__name__ = "TestModel"

    def test_check_core_get_conditions_site_model_with_deleted(self):
        """
        Test that ValueError is raised when 'deleted' is in conditions for 'site' model.
        """
        conditions = [("deleted", False), ("uuid", "test_uuid"), ("user_id", 1)]
        model_type = MagicMock()
        model_type.to_str.return_value = "site"

        with self.assertRaises(ValueError) as context:
            self.query_mixin.check_core_get_conditions(conditions, model_type)
        self.assertIn("Error - deleted present in conditions in site model - site has no deleted field.",
                      str(context.exception))

    def test_check_core_get_conditions_site_model_without_deleted(self):
        """
        Test that conditions pass when 'deleted' is not in conditions for 'site' model.
        """
        conditions = [("uuid", "test_uuid"), ("user_id", 1)]
        model_type = MagicMock()
        model_type.to_str.return_value = "site"

        result = self.query_mixin.check_core_get_conditions(conditions, model_type)
        self.assertEqual(result, conditions)

    def test_check_core_get_conditions_non_site_model_without_deleted(self):
        """
        Test that ValueError is raised when 'deleted' is missing in conditions for non-'site' model.
        """
        conditions = [("uuid", "test_uuid"), ("user_id", 1)]
        model_type = MagicMock()
        model_type.to_str.return_value = "page"

        with self.assertRaises(ValueError) as context:
            self.query_mixin.check_core_get_conditions(conditions, model_type)
        self.assertIn("Error - deleted not present in conditions - deleted must be present.", str(context.exception))

    def test_check_core_get_conditions_missing_uuid(self):
        """
        Test that ValueError is raised when 'uuid' is missing in conditions.
        """
        conditions = [("deleted", False), ("user_id", 1)]
        model_type = MagicMock()
        model_type.to_str.return_value = "page"

        with self.assertRaises(ValueError) as context:
            self.query_mixin.check_core_get_conditions(conditions, model_type)
        self.assertIn("Error - uuid not present in conditions - uuid must be present.", str(context.exception))

    def test_check_core_get_conditions_missing_user_id(self):
        """
        Test that ValueError is raised when 'user_id' is missing in conditions.
        """
        conditions = [("deleted", False), ("uuid", "test_uuid")]
        model_type = MagicMock()
        model_type.to_str.return_value = "page"

        with self.assertRaises(ValueError) as context:
            self.query_mixin.check_core_get_conditions(conditions, model_type)
        self.assertIn("Error - user_id not present in conditions - user_id must be present.", str(context.exception))

    def test_check_core_get_conditions_valid_conditions(self):
        """
        Test that conditions pass when all required fields are present.
        """
        conditions = [("deleted", False), ("uuid", "test_uuid"), ("user_id", 1)]
        model_type = MagicMock()
        model_type.to_str.return_value = "page"

        result = self.query_mixin.check_core_get_conditions(conditions, model_type)
        self.assertEqual(result, conditions)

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
        """
        Test the filter_one_by_conditions method with valid conditions and desired fields.
        """
        # Setup mock query
        mock_query = MagicMock()
        self.query_mixin.session.query.return_value = mock_query

        # Mock model with attributes 'field1' and 'field2'
        mock_model_value = MagicMock()
        setattr(mock_model_value, 'field1', 'value1')
        setattr(mock_model_value, 'field2', 'value2')
        self.query_mixin.model.value = mock_model_value

        # Define method arguments
        conditions = [("field1", "value1"), ("field2", "value2")]
        desired_fields = ["field1", "field2"]

        # Define return values
        mock_load_only.return_value = "mocked_load_only_result"
        mock_query.filter.return_value = mock_query
        mock_query.options.return_value = mock_query
        mock_query.one.return_value = "mocked_result"

        # Call method
        result = self.query_mixin.filter_one_by_conditions(conditions, desired_fields)

        # Assertions
        self.query_mixin.session.query.assert_called_once_with(mock_model_value)
        self.assertEqual(mock_query.filter.call_count, len(conditions))
        mock_query.filter.assert_any_call(getattr(mock_model_value, 'field1') == 'value1')
        mock_query.filter.assert_any_call(getattr(mock_model_value, 'field2') == 'value2')
        mock_load_only.assert_called_once_with(*desired_fields)
        mock_query.options.assert_called_once_with("mocked_load_only_result")
        mock_query.one.assert_called_once()
        self.assertEqual(result, "mocked_result")

        # Test without desired fields
        desired_fields = []
        mock_load_only.reset_mock()
        mock_query.reset_mock()
        mock_query.filter.return_value = mock_query
        mock_query.one.return_value = "mocked_result_no_fields"

        result = self.query_mixin.filter_one_by_conditions(conditions, desired_fields)

        # Assertions
        mock_load_only.assert_not_called()
        mock_query.options.assert_not_called()
        self.assertEqual(mock_query.filter.call_count, len(conditions))
        mock_query.one.assert_called_once()
        self.assertEqual(result, "mocked_result_no_fields")

    def test_filter_one_by_conditions_invalid_field(self):
        """
        Test the filter_one_by_conditions method when a condition field does not exist on the model.
        """
        # Setup mock query
        mock_query = MagicMock()
        self.query_mixin.session.query.return_value = mock_query

        # Mock model with only 'field1'
        mock_model_value = Mock(spec=['field1'])
        mock_model_value.field1 = 'value1'
        # 'field2' does not exist on the model
        self.query_mixin.model.value = mock_model_value

        # Define method arguments
        conditions = [("field1", "value1"), ("field2", "value2")]

        # Call method and expect ValueError
        with self.assertRaises(ValueError) as context:
            self.query_mixin.filter_one_by_conditions(conditions)

        # Assertions
        self.assertIn("Wrong conditions field -", str(context.exception))
        self.assertIn("doesn't have the field2 attribute.", str(context.exception))
        self.query_mixin.session.query.assert_called_once_with(mock_model_value)
        mock_query.filter.assert_called_once_with(getattr(mock_model_value, 'field1') == 'value1')
        # Ensure that filter was only called for 'field1' before exception was raised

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
