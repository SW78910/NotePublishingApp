import unittest
from unittest.mock import Mock, patch
from data_layer.record_map.record_map import RecordMap
# from server.tests.unittests.setup_models import BaseTestCase
from collections import namedtuple


class TestRecordMap(unittest.TestCase):
    # @patch("record_map.record_map.ModelSchemaMapping")
    def setUp(self):
        self.mock_model = Mock()
        self.mock_model.value.__name__ = 'MockModel'
        self.mock_schema = Mock()
        # mock_model_schema_map.instantiate_enum.return_value = self.mock_schema

    @patch("data_layer.record_map.record_map.ModelSchemaMapping")
    def test_record_map_init(self, mock_model_schema_map):
        mock_model_schema_map.instantiate_enum.return_value = self.mock_schema
        record_map = RecordMap(self.mock_model)

        self.assertEqual(record_map.model, self.mock_model)
        self.assertEqual(record_map.data, {})
        self.assertEqual(record_map.schema_mapping, self.mock_schema)

    @patch('data_layer.record_map.record_map.ModelSchemaMapping.instantiate_enum')
    def test_record_map_update(self, mock_instantiate_enum):
        mock_instantiate_enum.return_value = self.mock_schema
        self.mock_schema.validate.return_value = {'name': 'John', 'age': 30}

        record_map = RecordMap(self.mock_model)
        record_map.update({'name': 'John', 'age': 30})

        self.assertEqual(record_map.data, {'name': 'John', 'age': 30})
        self.mock_schema.validate.assert_called_once_with({'name': 'John', 'age': 30}, True)

    @patch('data_layer.record_map.record_map.ModelSchemaMapping')
    def test_record_map_validate_valid(self, mock_schema_mapping_class):
        mock_schema_mapping_class.instantiate_enum.return_value = self.mock_schema
        self.mock_schema.validate.return_value = {'name': 'John', 'age': 30}

        record_map = RecordMap(self.mock_model)
        record_map.data = {'name': 'John', 'age': 30}

        try:
            record_map.validate(flexible=True)
        except ValueError:
            self.fail("validate() raised ValueError unexpectedly!")

        self.mock_schema.validate.assert_called_once_with({'name': 'John', 'age': 30}, True)

    @patch('data_layer.record_map.record_map.ModelSchemaMapping')
    def test_record_map_validate_has_uuid(self, mock_model_schema_map):
        mock_model_schema_map.instantiate_enum.return_value = self.mock_schema

        record_map = RecordMap(self.mock_model)
        record_map.data = {'uuid': '1234'}
        try:
            record_map.validate_has_uuid()
        except ValueError:
            self.fail("validate_has_uuid() raised ValueError unexpectedly!")

    @patch('data_layer.record_map.record_map.ModelSchemaMapping')
    def test_record_map_validate_has_no_id(self, mock_model_schema_map):
        mock_model_schema_map.instantiate_enum.return_value = self.mock_schema

        record_map = RecordMap(self.mock_model)
        record_map.data = {}
        try:
            record_map.validate_has_no_id()
        except ValueError:
            self.fail("validate_has_no_id() raised ValueError unexpectedly!")

        record_map.data = {'id': '1234'}
        with self.assertRaises(ValueError):
            record_map.validate_has_no_id()

    @patch('data_layer.record_map.record_map.ModelSchemaMapping.instantiate_enum')
    def test_record_map_to_model_instance(self, mock_instantiate_enum):
        mock_instantiate_enum.return_value = self.mock_schema
        self.mock_schema.validate.return_value = {'name': 'John', 'age': 30}

        record_map = RecordMap(self.mock_model)
        record_map.update({'name': 'John', 'age': 30})

        self.mock_model.value.return_value = "test_instance"
        instance = record_map.to_model_instance()

        self.assertEqual(instance, "test_instance")
        self.mock_model.value.assert_called_once_with(name='John', age=30)

    @patch('data_layer.record_map.record_map.ModelSchemaMapping.instantiate_enum')
    def test_record_map_from_model_instance_all_fields(self, mock_instantiate_enum):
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

    @patch('data_layer.record_map.record_map.ModelSchemaMapping.instantiate_enum')
    def test_record_map_from_model_instance_desired_fields(self, mock_instantiate_enum):
        mock_instance = Mock()
        mock_instance.name = 'John'
        mock_instance.age = 30

        record_map = RecordMap.from_model_instance(self.mock_model, mock_instance, desired_fields=['name'])
        self.assertEqual(record_map.model, self.mock_model)
        self.assertEqual(record_map.data, {'name': 'John'})

    @patch('data_layer.record_map.record_map.ModelSchemaMapping.instantiate_enum')
    def test_record_map_from_model_instance_nonexistent_field(self, mock_instantiate_enum):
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