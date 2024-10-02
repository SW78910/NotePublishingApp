import unittest
from unittest.mock import Mock, patch
from sqlalchemy.orm import Session
from data_layer.models.helper_functions.components.core_models.base_dal import BaseComponentsDAL
from data_layer.record_map.record_map import RecordMap
from data_layer.models.helper_functions.components.core_models.model_mapping import ModelType


class TestBaseComponentsDAL(unittest.TestCase):
    def setUp(self):
        self.session = Mock(spec=Session)
        self.model = Mock()
        self.model.value.__name__ = 'TestModel'
        ModelType.instantiate_enum = Mock(return_value=self.model)
        self.base_dal = BaseComponentsDAL(self.session, 'test_model')

    def test_init(self):
        self.assertEqual(self.base_dal.session, self.session)
        self.assertEqual(self.base_dal.model, self.model)
        ModelType.instantiate_enum.assert_called_once_with(table_type='test_model')

    @patch('data_layer.models.helper_functions.components.base_dal.RecordMap')
    def test_create_success(self, mock_record_map):
        mock_instance = Mock()
        mock_record_map.to_model_instance.return_value = mock_instance
        mock_record_map.from_model_instance.return_value = 'result'

        result = self.base_dal.create(mock_record_map)

        mock_record_map.validate.assert_called_once_with(flexible=False)
        self.session.add.assert_called_once_with(mock_instance)
        self.assertEqual(result, 'result')

    def test_get_by_uuid_success(self):
        mock_instance = Mock()
        self.base_dal.filter_one_by_conditions = Mock(return_value=mock_instance)
        RecordMap.from_model_instance = Mock(return_value='result')

        result = self.base_dal.get_by_uuid('test-uuid', [])

        self.assertEqual(result, 'result')
        self.base_dal.filter_one_by_conditions.assert_called_once_with(
            conditions=[('uuid', 'test-uuid')],
            desired_fields=None
        )

    def test_get_by_uuid_not_found(self):
        self.base_dal.filter_one_by_conditions = Mock(return_value=None)
        self.base_dal.check_deleted_missing = Mock(side_effect=ValueError("Not found"))

        with self.assertRaises(ValueError):
            self.base_dal.get_by_uuid('test-uuid', [])

    def test_get_individual_by_condition_success(self):
        mock_instance = Mock()
        self.base_dal.filter_one_by_conditions = Mock(return_value=mock_instance)
        RecordMap.from_model_instance = Mock(return_value='result')

        result = self.base_dal.get_individual_by_condition([('field', 'value')])

        self.assertEqual(result, 'result')
        self.base_dal.filter_one_by_conditions.assert_called_once_with(
            conditions=[('field', 'value')],
            desired_fields=None
        )

    def test_get_individual_by_condition_not_found(self):
        self.base_dal.filter_one_by_conditions = Mock(return_value=None)

        with self.assertRaises(ValueError):
            self.base_dal.get_individual_by_condition([('field', 'value')])

    @patch('data_layer.models.helper_functions.components.base_dal.update')
    @patch('data_layer.models.helper_functions.components.base_dal.and_')
    def test_update_from_record_map_success(self, mock_and, mock_update):
        mock_record_map = Mock()
        mock_record_map.data = {'uuid': 'test-uuid', 'field': 'value'}
        mock_result = Mock()
        mock_result.rowcount = 1
        self.session.execute.return_value = mock_result

        result = self.base_dal.update_from_record_map(mock_record_map)

        self.assertTrue(result)
        mock_record_map.validate_has_no_id.assert_called_once()
        mock_record_map.validate_has_uuid.assert_called_once()
        mock_record_map.validate.assert_called_once_with(flexible=True)
        self.session.execute.assert_called_once()

    @patch('data_layer.models.helper_functions.components.base_dal.update')
    @patch('data_layer.models.helper_functions.components.base_dal.and_')
    def test_update_from_record_map_not_found(self, mock_and, mock_update):
        # Setup
        mock_record_map = Mock()
        mock_record_map.data = {'uuid': 'test-uuid'}
        mock_result = Mock()

        # Test with rowcount = 0
        mock_result.rowcount = 0
        self.session.execute.return_value = mock_result
        self.base_dal.check_deleted_missing = Mock(side_effect=ValueError("Not found"))

        with self.assertRaises(ValueError):
            self.base_dal.update_from_record_map(mock_record_map)

        # Test with rowcount = 2
        mock_result.rowcount = 2

        with self.assertRaises(ValueError) as context:
            self.base_dal.update_from_record_map(mock_record_map)
        self.assertEqual(str(context.exception), 'Multiple records updated: 2')

    def test_delete_success(self):
        mock_instance = Mock()
        self.session.query.return_value.filter_by.return_value.first.return_value = mock_instance

        self.base_dal.delete('test-uuid')

        self.session.delete.assert_called_once_with(mock_instance)

    def test_delete_not_found(self):
        self.session.query.return_value.filter_by.return_value.first.return_value = None

        with self.assertRaises(ValueError):
            self.base_dal.delete('test-uuid')


if __name__ == '__main__':
    unittest.main()
