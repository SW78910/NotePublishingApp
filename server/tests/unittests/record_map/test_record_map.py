import unittest
from unittest.mock import Mock, patch
from record_map.record_map import RecordMap
from server.tests.unittests.base_test import BaseTestCase
from collections import namedtuple


class TestRecordMap(BaseTestCase):
    def setUp(self):
        super().setUp()
        self.mock_model = Mock()
        self.mock_model.__name__ = 'MockModel'

    def test_record_map_init(self):
        record_map = RecordMap(self.mock_model)
        self.assertEqual(record_map.model, self.mock_model)
        self.assertEqual(record_map.data, {})

    def test_record_map_update(self):
        record_map = RecordMap(self.mock_model)
        record_map.update({'name': 'John', 'age': 30})
        self.assertEqual(record_map.data, {'name': 'John', 'age': 30})

    @patch('record_map.record_map.inspect')
    def test_record_map_validate_valid(self, mock_inspect):
        mock_inspector = Mock()
        mock_inspector.columns.keys.return_value = ['name', 'age']
        mock_inspect.return_value = mock_inspector

        record_map = RecordMap(self.mock_model)
        record_map.data = {'name': 'John', 'age': 30}

        try:
            record_map.validate()
        except ValueError:
            self.fail("validate() raised ValueError unexpectedly!")

    @patch('record_map.record_map.inspect')
    def test_record_map_validate_invalid(self, mock_inspect):
        mock_inspector = Mock()
        mock_inspector.columns.keys.return_value = ['name', 'age']
        mock_inspect.return_value = mock_inspector

        record_map = RecordMap(self.mock_model)
        record_map.update({'name': 'John', 'invalid_field': 'value'})

        with self.assertRaises(ValueError):
            record_map.validate()

    def test_record_map_to_model_instance(self):
        record_map = RecordMap(self.mock_model)
        record_map.update({'name': 'John', 'age': 30})
        instance = record_map.to_model_instance()
        self.assertEqual(instance, self.mock_model.return_value)
        self.mock_model.assert_called_once_with(name='John', age=30)

    def test_record_map_from_model_instance_all_fields(self):
        mock_instance = Mock()
        mock_instance.__table__ = Mock()
        mock_column1 = Mock()
        mock_column1.name = 'name'
        mock_column2 = Mock()
        mock_column2.name = 'age'
        mock_instance.__table__.columns = [mock_column1, mock_column2]
        mock_instance.name = 'John'
        mock_instance.age = 30

        record_map = RecordMap.from_model_instance(self.mock_model, mock_instance)
        self.assertEqual(record_map.model, self.mock_model)
        self.assertEqual(record_map.data, {'name': 'John', 'age': 30})

    def test_record_map_from_model_instance_desired_fields(self):
        mock_instance = Mock()
        mock_instance.name = 'John'
        mock_instance.age = 30

        record_map = RecordMap.from_model_instance(self.mock_model, mock_instance, desired_fields=['name'])
        self.assertEqual(record_map.model, self.mock_model)
        self.assertEqual(record_map.data, {'name': 'John'})

    def test_record_map_from_model_instance_nonexistent_field(self):
        # We create a class to mock the DB instance - because using mock objects caused errors as
        # the mock would add a new attribute when you passed in 'nonexistent_field' - so it'd pass
        # the method's logic.
        class MockInstance:
            def __init__(self, name):
                self.name = name

        # Instantiate the MockInstance class
        mock_instance = MockInstance(name='John')

        # Create a simple named tuple or a custom class to simulate the SQLAlchemy column
        Column = namedtuple('Column', ['name'])

        # Mock the __table__ attribute with a real object instead of a Mock
        mock_instance.__table__ = Mock()
        mock_instance.__table__.columns = [Column(name='name')]

        record_map = RecordMap.from_model_instance(self.mock_model, mock_instance,
                                                   desired_fields=['name', 'nonexistent'])
        self.assertEqual(record_map.model, self.mock_model)
        self.assertEqual(record_map.data, {'name': 'John'})


if __name__ == '__main__':
    unittest.main()