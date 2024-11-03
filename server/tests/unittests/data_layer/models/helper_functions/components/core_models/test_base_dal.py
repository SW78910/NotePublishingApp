import unittest
from unittest.mock import Mock, patch, call
from sqlalchemy import func
from sqlalchemy.orm import Session
from data_layer.models.helper_functions.components.core_models.base_dal import BaseComponentsDAL
from data_layer.record_map.record_map import RecordMap
from data_layer.models.helper_functions.components.core_models.model_mapping import ModelType


class TestBaseComponentsDAL(unittest.TestCase):
    @patch('data_layer.models.helper_functions.components.core_models.model_mapping.ModelType.instantiate_enum')
    @patch('data_layer.database.dal.session')
    def setUp(self, mock_dal_session, mock_instantiate_enum):
        # Create a mock session
        self.session = Mock(spec=Session)
        mock_dal_session.return_value = self.session

        # Create a mock model
        self.model = Mock()
        self.model.value.__name__ = 'TestModel'
        mock_instantiate_enum.return_value = self.model

        # Save the mocks for use in test methods if needed
        self.mock_session = mock_dal_session
        self.mock_instantiate_enum = mock_instantiate_enum

        # Instantiate BaseComponentsDAL
        self.base_dal = BaseComponentsDAL('test_model')

    def test_init(self):
        # Test that the initialization sets up the correct attributes
        self.assertEqual(self.base_dal.session, self.session)
        self.assertEqual(self.base_dal.model, self.model)
        self.mock_instantiate_enum.assert_called_once_with(table_type='test_model')
        self.mock_session.assert_called_once()

    @patch('data_layer.models.helper_functions.components.core_models.base_dal.RecordMap.from_model_instance')
    def test_create_success(self, mock_from_model_instance):
        # Mock RecordMap
        mock_record_map = Mock()
        mock_record_map.check_schema_presence.return_value = None
        mock_record_map.schema.model_dump.return_value = {'field': 'value'}

        # Mock model instance creation
        mock_instance = Mock()
        self.model.value.return_value = mock_instance

        # Mock commit_or_rollback
        self.base_dal.commit_or_rollback = Mock()

        # Mock from_model_instance
        mock_from_model_instance.return_value = 'result'

        # Call create method
        result = self.base_dal.create(mock_record_map)

        # Assertions
        mock_record_map.check_schema_presence.assert_called_once_with(schema_type="create")
        self.model.value.assert_called_once_with(**{'field': 'value'})
        self.session.add.assert_called_once_with(mock_instance)
        self.base_dal.commit_or_rollback.assert_called_once()
        mock_from_model_instance.assert_called_once_with(self.model, mock_instance, operation_type="create")
        self.assertEqual(result, 'result')

    @patch('data_layer.models.helper_functions.components.core_models.base_dal.BaseComponentsDAL.get_one_by_conditions')
    def test_create_site_exists(self, mock_get_one_by_conditions):
        # Set model to ModelType.SITE
        self.base_dal.model = ModelType.SITE

        # Mock RecordMap
        mock_record_map = Mock()
        mock_record_map.check_schema_presence.return_value = None
        mock_record_map.schema.user_id = 1
        mock_record_map.schema.uuid = 'uuid'

        # Mock get_one_by_conditions to return a value
        mock_get_one_by_conditions.return_value = 'existing_site'

        # Call create method and expect ValueError
        with self.assertRaises(ValueError) as context:
            self.base_dal.create(mock_record_map)

        self.assertEqual(str(context.exception), "Can't create site - can only have one site per user.")
        mock_record_map.check_schema_presence.assert_called_once_with(schema_type="create")
        mock_get_one_by_conditions.assert_called_once_with(conditions=[("user_id", 1), ("uuid", 'uuid')])

    @patch('data_layer.models.helper_functions.components.core_models.base_dal.RecordMap.from_model_instance')
    def test_get_one_by_conditions_success(self, mock_from_model_instance):
        # Mock methods
        self.base_dal.check_core_get_conditions = Mock(return_value=[('field', 'value')])
        self.base_dal.filter_one_by_conditions = Mock(return_value='instance')
        mock_from_model_instance.return_value = 'result'

        # Call get_one_by_conditions
        result = self.base_dal.get_one_by_conditions([('field', 'value')])

        # Assertions
        self.base_dal.check_core_get_conditions.assert_called_once_with(
            conditions=[('field', 'value')], model_type=self.model)
        self.base_dal.filter_one_by_conditions.assert_called_once_with(conditions=[('field', 'value')])
        mock_from_model_instance.assert_called_once_with(model=self.model, instance='instance', operation_type="get")
        self.assertEqual(result, 'result')

    def test_get_one_by_conditions_not_found(self):
        # Mock methods
        self.base_dal.check_core_get_conditions = Mock(return_value=[('user_id', 1), ('uuid', 'uuid')])
        self.base_dal.filter_one_by_conditions = Mock(return_value=None)
        self.base_dal.missing_checks = Mock()

        # Call get_one_by_conditions
        self.base_dal.get_one_by_conditions([('user_id', 1), ('uuid', 'uuid')])

        # Assertions
        self.base_dal.check_core_get_conditions.assert_called_once_with(
            conditions=[('user_id', 1), ('uuid', 'uuid')], model_type=self.model)
        self.base_dal.filter_one_by_conditions.assert_called_once_with(conditions=[('user_id', 1), ('uuid', 'uuid')])
        self.base_dal.missing_checks.assert_called_once_with(user_id=1, uuid='uuid')

    @patch('data_layer.models.helper_functions.components.core_models.base_dal.RecordMap.from_model_instance')
    def test_get_desired_fields_by_user_id_and_uuid_success(self, mock_from_model_instance):
        # Mock methods
        self.base_dal.desired_fields_error_handling = Mock()
        self.base_dal.check_core_get_conditions = Mock(return_value=[('user_id', 1), ('uuid', 'uuid1')])
        self.base_dal.filter_one_by_conditions = Mock(return_value='instance')
        mock_from_model_instance.return_value = 'result'

        # Call method
        result = self.base_dal.get_desired_fields_by_user_id_and_uuid(
            conditions=[('user_id', 1), ('uuid', 'uuid1')],
            desired_fields=['field1', 'field2'],
            recursive=False
        )

        # Assertions
        self.base_dal.desired_fields_error_handling.assert_called_once_with(
            desired_fields=['field1', 'field2'], recursive=False)
        self.base_dal.check_core_get_conditions.assert_called_once_with(
            conditions=[('user_id', 1), ('uuid', 'uuid1')], model_type=self.model)
        self.base_dal.filter_one_by_conditions.assert_called_once_with(
            conditions=[('user_id', 1), ('uuid', 'uuid1')], desired_fields=['field1', 'field2'])
        mock_from_model_instance.assert_called_once_with(
            model=self.model, instance='instance', operation_type="update")
        self.assertEqual(result, 'result')

    def test_get_desired_fields_by_user_id_and_uuid_not_found(self):
        # Mock methods
        self.base_dal.desired_fields_error_handling = Mock()
        self.base_dal.check_core_get_conditions = Mock(return_value=[('user_id', 1), ('uuid', 'uuid1')])
        self.base_dal.filter_one_by_conditions = Mock(return_value=None)
        self.base_dal.missing_checks = Mock()

        # Call method
        self.base_dal.get_desired_fields_by_user_id_and_uuid(
            conditions=[('user_id', 1), ('uuid', 'uuid1')],
            desired_fields=['field1', 'field2'],
            recursive=False
        )

        # Assertions
        self.base_dal.desired_fields_error_handling.assert_called_once_with(
            desired_fields=['field1', 'field2'], recursive=False)
        self.base_dal.check_core_get_conditions.assert_called_once_with(
            conditions=[('user_id', 1), ('uuid', 'uuid1')], model_type=self.model)
        self.base_dal.filter_one_by_conditions.assert_called_once_with(
            conditions=[('user_id', 1), ('uuid', 'uuid1')], desired_fields=['field1', 'field2'])
        self.base_dal.missing_checks.assert_called_once_with(user_id=1, uuid='uuid1')

    @patch('data_layer.models.helper_functions.components.core_models.base_dal.RecordMap.from_model_instance')
    @patch('data_layer.models.helper_functions.components.core_models.base_dal.func')
    @patch('data_layer.models.helper_functions.components.core_models.base_dal.load_only')
    def test_get_children_success(self, mock_load_only, mock_func, mock_from_model_instance):
        # Mock child model
        child_model = Mock()
        child_model.value = Mock()
        self.model.get_child_model = Mock(return_value=child_model)

        # Mock query
        mock_query = Mock()
        mock_query.options.return_value = mock_query
        mock_query.filter.return_value = mock_query
        mock_query.all.return_value = ['child1', 'child2']

        # Mock subquery
        mock_subquery = Mock()
        mock_subquery.filter.return_value = mock_query
        self.session.query.side_effect = [mock_query, mock_subquery]

        # Mock func.unnest
        mock_unnest_result = Mock()
        mock_func.unnest.return_value = mock_unnest_result
        mock_unnest_result.filter.return_value = mock_query

        # Manually mock the return value of child_model.value.uuid.in_()
        mock_in_condition = Mock()
        child_model.value.uuid.in_.return_value = mock_in_condition

        # Mock RecordMap
        record_map1 = Mock()
        record_map2 = Mock()
        mock_from_model_instance.side_effect = [record_map1, record_map2]

        # Call method without desired fields
        result = self.base_dal.get_children(
            user_id=1,
            parent_uuids=['uuid1', 'uuid2'],
            conditions=[('status', 'active')],
            desired_fields=['field1', 'field2']
        )

        # Assertions for beginning of method
        self.model.get_child_model.assert_called_once()
        self.session.query.assert_any_call(child_model.value)

        # Test desired fields logic
        mock_load_only.assert_called_once_with(*['field1', 'field2'])
        mock_query.options.assert_called_once_with(mock_load_only.return_value)

        # Core Query Logic
        mock_query.filter.assert_any_call(child_model.value.user_id == 1)
        mock_query.filter.assert_any_call(child_model.value.user_id == 1, mock_in_condition)  # Tests the second query in the core query
        self.session.query.assert_any_call(mock_unnest_result)  # Tests our self.session being called by func.unnest
        mock_func.unnest.assert_called_once_with(self.model.value.children)  # Tests the func.unnest being called as expected
        mock_subquery.filter.assert_any_call(self.model.value.uuid.in_(['uuid1', 'uuid2']))  # Tests our second self.session.query call
        self.model.value.uuid.in_.assert_any_call(['uuid1', 'uuid2'])

        # Conditions if statement
        mock_query.filter.assert_any_call(getattr(child_model.value, 'status') == 'active')

        # Query.all assertions
        mock_query.all.assert_called_once()

        # Record Map assertions
        mock_from_model_instance.assert_any_call(model=self.model, instance='child1', operation_type="get")
        mock_from_model_instance.assert_any_call(model=self.model, instance='child2', operation_type="get")
        self.assertEqual(result, [record_map1, record_map2])

    @patch('data_layer.models.helper_functions.components.core_models.base_dal.RecordMap.from_model_instance')
    @patch('data_layer.models.helper_functions.components.core_models.base_dal.func')
    @patch('data_layer.models.helper_functions.components.core_models.base_dal.load_only')
    def test_get_children_invalid_condition_field(self, mock_load_only, mock_func, mock_from_model_instance):
        # Mock child model
        child_model = Mock()
        child_model.value = Mock()

        # Set up the mock so that 'invalid_field' does NOT exist on child_model.value
        del child_model.value.invalid_field  # Make sure the field doesn't exist on child_model.value
        self.model.get_child_model = Mock(return_value=child_model)

        # Mock query
        mock_query = Mock()
        self.session.query.return_value = mock_query

        # Call method with invalid condition field
        with self.assertRaises(ValueError) as context:
            self.base_dal.get_children(
                user_id=1,
                parent_uuids=['uuid1', 'uuid2'],
                conditions=[('invalid_field', 'some_value')],  # Invalid field
                desired_fields=['field1', 'field2']
            )

        # Assert the error message
        self.assertIn("doesn't have the invalid_field attribute", str(context.exception))

        # Ensure no unnecessary database interaction happened
        mock_query.all.assert_not_called()
        mock_from_model_instance.assert_not_called()

    @patch('data_layer.models.helper_functions.components.core_models.base_dal.update')
    @patch('data_layer.models.helper_functions.components.core_models.base_dal.and_')
    def test_update_from_record_map_success(self, mock_and_, mock_update):
        # Mock RecordMap
        mock_record_map = Mock()
        mock_record_map.check_schema_presence.return_value = None
        mock_record_map.schema.uuid = 'uuid'
        mock_record_map.schema.user_id = 1
        mock_record_map.schema.model_dump.return_value = {'field': 'value'}

        # Mock session.execute
        mock_result = Mock()
        mock_result.rowcount = 1
        self.session.execute.return_value = mock_result

        # Mock commit_or_rollback
        self.base_dal.commit_or_rollback = Mock()

        # Mock get_one_by_conditions
        self.base_dal.get_one_by_conditions = Mock(return_value='result')

        # Call method
        result = self.base_dal.update_from_record_map(mock_record_map)

        # Assertions
        mock_record_map.check_schema_presence.assert_called_once_with(schema_type="update")
        self.session.execute.assert_called_once()
        self.base_dal.commit_or_rollback.assert_called_once()
        self.base_dal.get_one_by_conditions.assert_called_once_with(
            conditions=[("user_id", 1), ("uuid", 'uuid')])
        self.assertEqual(result, 'result')

    @patch('data_layer.models.helper_functions.components.core_models.base_dal.update')
    @patch('data_layer.models.helper_functions.components.core_models.base_dal.and_')
    def test_update_from_record_map_no_rows_updated(self, mock_and_, mock_update):
        # Mock RecordMap
        mock_record_map = Mock()
        mock_record_map.check_schema_presence.return_value = None
        mock_record_map.schema.uuid = 'uuid'
        mock_record_map.schema.user_id = 1
        mock_record_map.schema.model_dump.return_value = {'field': 'value'}

        # Mock session.execute
        mock_result = Mock()
        mock_result.rowcount = 0
        self.session.execute.return_value = mock_result

        # Call method
        mock_missing_checks = Mock()
        self.base_dal.missing_checks = mock_missing_checks
        self.base_dal.commit_or_rollback = Mock()
        result = self.base_dal.update_from_record_map(mock_record_map)

        # Assertions
        mock_missing_checks.assert_called_once_with(user_id=1, uuid='uuid')
        self.base_dal.commit_or_rollback.assert_not_called()
        self.assertEqual(result, False)

    @patch('data_layer.models.helper_functions.components.core_models.base_dal.update')
    @patch('data_layer.models.helper_functions.components.core_models.base_dal.and_')
    def test_update_from_record_map_multiple_rows_updated(self, mock_and_, mock_update):
        # Mock RecordMap
        mock_record_map = Mock()
        mock_record_map.check_schema_presence.return_value = None
        mock_record_map.schema.uuid = 'uuid'
        mock_record_map.schema.user_id = 1
        mock_record_map.schema.model_dump.return_value = {'field': 'value'}

        # Mock session.execute
        mock_result = Mock()
        mock_result.rowcount = 2
        self.session.execute.return_value = mock_result

        # Call method and expect ValueError
        with self.assertRaises(ValueError) as context:
            self.base_dal.update_from_record_map(mock_record_map)

        self.assertEqual(str(context.exception), "Multiple records updated: 2")

    def test_delete_success(self):
        # Mock model type
        self.base_dal.model = Mock()
        self.base_dal.model.value.__name__ = 'TestModel'

        # Mock instance
        mock_instance = Mock()
        mock_instance.deleted = True
        self.session.query.return_value.filter_by.return_value.first.return_value = mock_instance

        # Mock commit_or_rollback
        self.base_dal.commit_or_rollback = Mock()

        # Call delete
        result = self.base_dal.delete(uuid='uuid', user_id=1)

        # Assertions
        self.session.query.assert_called_once_with(self.base_dal.model.value)
        self.session.delete.assert_called_once_with(mock_instance)
        self.base_dal.commit_or_rollback.assert_called_once()
        self.assertTrue(result)

    def test_delete_not_deleted_yet(self):
        # Mock model type
        self.base_dal.model = Mock()
        self.base_dal.model.value.__name__ = 'TestModel'

        # Mock instance
        mock_instance = Mock()
        mock_instance.deleted = False
        self.session.query.return_value.filter_by.return_value.first.return_value = mock_instance

        # Call delete and expect ValueError
        with self.assertRaises(ValueError) as context:
            self.base_dal.delete(uuid='uuid', user_id=1)

        self.assertEqual(str(context.exception), "User: 1 isn't deleted. Soft delete before hard deleting.")

    def test_delete_not_found(self):
        # Mock model type
        self.base_dal.model = Mock()
        self.base_dal.model.value.__name__ = 'TestModel'

        # Mock no instance found
        self.session.query.return_value.filter_by.return_value.first.return_value = None

        # Call delete and expect ValueError
        with self.assertRaises(ValueError) as context:
            self.base_dal.delete(uuid='uuid', user_id=1)

        self.assertEqual(str(context.exception), "No TestModel found with uuid uuid")

    def test_delete_site(self):
        # Set model to ModelType.SITE
        self.base_dal.model = ModelType.SITE

        # Call delete and expect ValueError
        with self.assertRaises(ValueError) as context:
            self.base_dal.delete(uuid='uuid', user_id=1)

        self.assertEqual(str(context.exception), "Can't delete site - site is tied to the user.")


if __name__ == '__main__':
    unittest.main()