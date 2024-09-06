import unittest
from unittest.mock import Mock, patch
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session
from models.helper_functions.base_dal import BaseDAL
from record_map.record_map import RecordMap


class TestBaseDAL(unittest.TestCase):
    def setUp(self):
        self.session = Mock(spec=Session)
        self.model = Mock()
        self.model.__name__ = 'TestModel'
        self.base_dal = BaseDAL(self.session, self.model)

    def test_init(self):
        self.assertEqual(self.base_dal.session, self.session)
        self.assertEqual(self.base_dal.model, self.model)

    @patch('models.base_dal.RecordMap')
    def test_create_success(self, mock_record_map):
        # Setup
        mock_instance = Mock()
        mock_record_map.to_model_instance.return_value = mock_instance
        mock_record_map.from_model_instance.return_value = 'result'

        # Execute
        result = self.base_dal.create(mock_record_map)

        # Assert
        mock_record_map.validate.assert_called_once_with(flexible=False)
        self.session.add.assert_called_once_with(mock_instance)
        self.session.commit.assert_called_once()
        self.assertEqual(result, 'result')

    @patch('models.base_dal.RecordMap')
    def test_create_error(self, mock_record_map):
        # Setup
        self.session.add.side_effect = SQLAlchemyError("Test error")

        # Execute and Assert
        with self.assertRaises(ValueError) as context:
            self.base_dal.create(mock_record_map)

        self.assertIn("Database error occurred", str(context.exception))
        self.session.rollback.assert_called_once()

    def test_get_success(self):
        # Setup
        mock_instance = Mock()
        self.session.query.return_value.filter_by.return_value.first.return_value = mock_instance
        RecordMap.from_model_instance = Mock(return_value='result')

        # Execute
        result = self.base_dal.get('test-uuid')

        # Assert
        self.assertEqual(result, 'result')
        self.session.query.assert_called_once_with(self.model)
        self.session.query.return_value.filter_by.assert_called_once_with(uuid='test-uuid', deleted=False)

    def test_get_deleted(self):
        # Setup
        self.session.query.return_value.filter_by.return_value.first.side_effect = [None, Mock()]

        # Execute and Assert
        with self.assertRaises(ValueError) as context:
            self.base_dal.get('test-uuid')

        self.assertIn("instance with uuid test-uuid is marked as deleted", str(context.exception))

    def test_get_not_found(self):
        # Setup
        self.session.query.return_value.filter_by.return_value.first.return_value = None

        # Execute and Assert
        with self.assertRaises(ValueError) as context:
            self.base_dal.get('test-uuid')

        self.assertIn("No TestModel instance found with uuid test-uuid", str(context.exception))

    @patch('models.base_dal.update')
    @patch('models.base_dal.and_')
    def test_update_id_exists(self, mock_and, mock_update):
        # Setup: If 'id' is present in record_map.data, raise ValueError
        mock_record_map = Mock()
        mock_record_map.data = {'id': 'test-id', 'field': 'value'}

        # Execute and Assert
        with self.assertRaises(ValueError) as context:
            self.base_dal.update_from_record_map(mock_record_map)

        self.assertIn("Cannot change ID.", str(context.exception))
        mock_record_map.validate.assert_not_called()
        self.session.execute.assert_not_called()

    @patch('models.base_dal.update')
    @patch('models.base_dal.and_')
    def test_update_success(self, mock_and, mock_update):
        # Setup: Valid update case where `uuid` is present and should be used in the query, but not updated
        mock_record_map = Mock()
        mock_record_map.data = {'uuid': 'test-uuid', 'field': 'value'}
        mock_result = Mock()
        mock_result.rowcount = 1
        self.session.execute.return_value = mock_result

        # Execute
        result = self.base_dal.update_from_record_map(mock_record_map)

        # Assert
        self.assertTrue(result)
        mock_record_map.validate.assert_called_once_with(flexible=True)
        mock_update.assert_called_once_with(self.model)
        mock_and.assert_called_once_with(self.model.uuid == 'test-uuid', self.model.deleted == False)
        self.session.execute.assert_called_once()
        self.session.commit.assert_called_once()

        # Ensure uuid is not in update_dict
        self.session.execute.assert_called_once_with(
            mock_update(self.model)
            .where(mock_and())
            .values(field='value')  # Ensure `uuid` is not included
        )

    @patch('models.base_dal.update')
    @patch('models.base_dal.and_')
    def test_update_not_found(self, mock_and, mock_update):
        # Setup: Row not found for the given uuid, expecting ValueError
        mock_record_map = Mock()
        mock_record_map.data = {'uuid': 'test-uuid'}
        mock_result = Mock()
        mock_result.rowcount = 0
        self.session.execute.return_value = mock_result
        self.session.query.return_value.filter_by.return_value.first.return_value = None

        # Execute and Assert
        with self.assertRaises(ValueError) as context:
            self.base_dal.update_from_record_map(mock_record_map)

        self.assertIn("No TestModel found with uuid test-uuid", str(context.exception))

    @patch('models.base_dal.update')
    @patch('models.base_dal.and_')
    def test_update_marked_as_deleted(self, mock_and, mock_update):
        # Setup: Instance is found but marked as deleted, expecting ValueError
        mock_record_map = Mock()
        mock_record_map.data = {'uuid': 'test-uuid'}
        mock_result = Mock()
        mock_result.rowcount = 0
        self.session.execute.return_value = mock_result
        self.session.query.return_value.filter_by.return_value.first.return_value = "deleted_instance"

        # Execute and Assert
        with self.assertRaises(ValueError) as context:
            self.base_dal.update_from_record_map(mock_record_map)

        self.assertIn("TestModel with uuid test-uuid is marked as deleted.", str(context.exception))

    @patch('models.base_dal.update')
    @patch('models.base_dal.and_')
    def test_update_database_error(self, mock_and, mock_update):
        # Setup: Simulate a database error
        mock_record_map = Mock()
        mock_record_map.data = {'uuid': 'test-uuid', 'field': 'value'}
        self.session.execute.side_effect = SQLAlchemyError("Test DB error")

        # Execute and Assert
        with self.assertRaises(ValueError) as context:
            self.base_dal.update_from_record_map(mock_record_map)

        self.assertIn("Database error occurred", str(context.exception))
        self.session.rollback.assert_called_once()

    def test_delete_success(self):
        # Setup
        mock_instance = Mock()
        self.session.query.return_value.filter_by.return_value.first.return_value = mock_instance

        # Execute
        self.base_dal.delete('test-uuid')

        # Assert
        self.session.delete.assert_called_once_with(mock_instance)
        self.session.commit.assert_called_once()

    def test_delete_not_found(self):
        # Setup
        self.session.query.return_value.filter_by.return_value.first.return_value = None

        # Execute and Assert
        with self.assertRaises(ValueError) as context:
            self.base_dal.delete('test-uuid')

        self.assertIn("No TestModel found with uuid test-uuid", str(context.exception))


if __name__ == '__main__':
    unittest.main()
