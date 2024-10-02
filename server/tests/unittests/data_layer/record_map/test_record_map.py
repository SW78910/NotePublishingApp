import unittest
from unittest.mock import Mock, patch
from data_layer.record_map.record_map import RecordMap
from data_layer.schemas.components.models.model_schema_mapping import CreateSchemas, UpdateSchemas, GetSchemas
from data_layer.schemas.components.models.models import UpdateSiteSchema


class TestRecordMap(unittest.TestCase):
    def setUp(self):
        self.mock_model = Mock()
        self.mock_model.value.__name__ = 'MockModel'
        self.mock_parent_schema_class = Mock()
        self.mock_parent_schema_class.value = Mock()
        self.mock_schema = Mock()

    @patch("data_layer.record_map.record_map.ModelSchemaMapping")
    def test_record_map_init(self, mock_model_schema_map):
        mock_model_schema_map.instantiate_enum.return_value = "mock_parent_schema_class"
        record_map = RecordMap(self.mock_model)

        self.assertEqual(record_map.model, self.mock_model)
        self.assertEqual(record_map.parent_schema_class, "mock_parent_schema_class")
        self.assertEqual(record_map.schema, None)

    @patch('data_layer.record_map.record_map.ModelSchemaMapping')
    @patch('data_layer.record_map.record_map.ModelOperationType')
    def test_record_map_populate(self, mock_model_operation_type, mock_model_schema_mapping):
        data = {
            "test_field": "test_value"
        }

        mock_model_schema_mapping.instantiate_enum.return_value = self.mock_parent_schema_class
        mock_model_operation_type.instantiate_enum.return_value = "test_model_operation_type"
        mock_return_schema = Mock()
        mock_return_schema.model_validate.return_value = "return_schema"
        self.mock_parent_schema_class.value.return_schema.return_value = mock_return_schema

        record_map = RecordMap(self.mock_model)
        record_map.populate(data=data, operation_type="test_operation_type")

        self.assertEqual(record_map.schema, "return_schema")
        mock_model_operation_type.instantiate_enum.assert_called_once_with(operation_type="test_operation_type")
        self.mock_parent_schema_class.value.return_schema.assert_called_once_with(operation_type="test_model_operation_type")
        mock_return_schema.model_validate.assert_called_once_with(data)

    @patch('data_layer.record_map.record_map.ModelSchemaMapping')
    @patch('data_layer.record_map.record_map.ModelOperationType')
    def test_check_schema_presence_no_schema(self, mock_model_operation_type, mock_model_schema_mapping):
        record_map = RecordMap(self.mock_model)

        with self.assertRaises(ValueError) as context:
            record_map.check_schema_presence("CREATE")

        self.assertEqual(str(context.exception), "self.schema is None - must have a schema in the RecordMap.")

    @patch('data_layer.record_map.record_map.ModelSchemaMapping')
    @patch('data_layer.record_map.record_map.ModelOperationType')
    def test_check_schema_presence_wrong_schema_type(self, mock_model_operation_type, mock_model_schema_mapping):
        record_map = RecordMap(self.mock_model)

        mock_schema = Mock(spec=GetSchemas.__args__[0])  # Use the first type in GetSchemas union
        record_map.schema = mock_schema

        mock_operation_instance = Mock()
        mock_operation_instance.value = "UPDATE"
        mock_model_operation_type.instantiate_enum.return_value = mock_operation_instance

        with self.assertRaises(ValueError) as context:
            record_map.check_schema_presence("UPDATE")

        self.assertEqual(str(context.exception), "RecordMap schema isn't of the update schema type.")
        mock_model_operation_type.instantiate_enum.assert_called_once_with(operation_type="UPDATE")

    @patch('data_layer.record_map.record_map.ModelSchemaMapping')
    @patch('data_layer.record_map.record_map.ModelOperationType')
    def test_check_schema_presence_correct_schema_types(self, mock_model_operation_type, mock_model_schema_mapping):
        record_map = RecordMap(self.mock_model)

        # Test UPDATE schema
        mock_update_schema = Mock(spec=UpdateSchemas.__args__[0])  # Use the first type in UpdateSchemas union
        record_map.schema = mock_update_schema
        mock_model_operation_type.instantiate_enum.return_value = Mock(value="UPDATE")
        record_map.check_schema_presence("UPDATE")

        # Test GET schema
        mock_get_schema = Mock(spec=GetSchemas.__args__[0])  # Use the first type in GetSchemas union
        record_map.schema = mock_get_schema
        mock_model_operation_type.instantiate_enum.return_value = Mock(value="GET")
        record_map.check_schema_presence("GET")

        # Test CREATE schema
        mock_create_schema = Mock(spec=CreateSchemas.__args__[0])  # Use the first type in CreateSchemas union
        record_map.schema = mock_create_schema
        mock_model_operation_type.instantiate_enum.return_value = Mock(value="CREATE")
        record_map.check_schema_presence("CREATE")

        # Verify that instantiate_enum was called the correct number of times
        self.assertEqual(mock_model_operation_type.instantiate_enum.call_count, 3)

    @patch('data_layer.record_map.record_map.ModelSchemaMapping')
    @patch('data_layer.record_map.record_map.ModelOperationType')
    def test_from_model_instance(self, mock_model_operation_type, mock_model_schema_mapping):
        mock_instance = Mock()
        mock_schema_class = Mock()
        mock_schema_class.model_validate.return_value = "validated_schema"

        mock_model_schema_mapping.instantiate_enum.return_value = self.mock_parent_schema_class
        mock_model_operation_type.instantiate_enum.return_value = "test_model_operation_type"
        self.mock_parent_schema_class.value.value.return_schema.return_value = mock_schema_class

        record_map = RecordMap.from_model_instance(self.mock_model, mock_instance, "test_operation_type")

        self.assertEqual(record_map.model, self.mock_model)
        self.assertEqual(record_map.schema, "validated_schema")
        mock_model_operation_type.instantiate_enum.assert_called_once_with(operation_type="test_operation_type")
        self.mock_parent_schema_class.value.value.return_schema.assert_called_once_with(
            operation_type="test_model_operation_type")
        mock_schema_class.model_validate.assert_called_once_with(mock_instance)

