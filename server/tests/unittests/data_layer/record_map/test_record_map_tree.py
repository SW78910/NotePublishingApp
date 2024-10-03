import unittest
from unittest.mock import Mock, patch
from data_layer.record_map.record_map import RecordMap
from data_layer.record_map.record_map_tree import RecordMapTree
from data_layer.models.helper_functions.components.core_models.model_mapping import ModelType


class TestRecordMapTree(unittest.TestCase):

    @patch("data_layer.record_map.record_map.RecordMap")
    def setUp(self, mock_record_map):
        self.mock_model = Mock()
        self.mock_record_map = mock_record_map
        self.mock_record_map.model = self.mock_model
        self.tree = RecordMapTree(self.mock_record_map)

    def test_init(self):
        self.assertEqual(self.tree.record_map, self.mock_record_map)
        self.assertEqual(self.tree.children, [])

    def test_add_child(self):
        child_tree = RecordMapTree(self.mock_record_map)
        self.tree.add_child(child_tree)
        self.assertEqual(len(self.tree.children), 1)
        self.assertEqual(self.tree.children[0], child_tree)

    def test_populate_children(self):
        child_record_maps = [Mock(spec=RecordMap) for _ in range(3)]
        result = self.tree.populate_children(child_record_maps)
        self.assertEqual(result, self.tree)
        self.assertEqual(len(self.tree.children), 3)

    def test_traverse_to_dict_no_children(self):
        self.mock_model.to_str_plural.return_value = 'model_1'
        self.mock_record_map.schema.model_dump.return_value = {'id': 1, 'name': 'Test'}

        result = self.tree.traverse_to_dict()

        expected = {'model_1': [{'id': 1, 'name': 'Test'}]}
        self.assertEqual(result, expected)

    def test_traverse_to_dict_with_children(self):
        self.mock_model.to_str_plural.return_value = 'model_1'
        self.mock_model.get_child_model.return_value.to_str_plural.return_value = 'model_2'
        self.mock_record_map.schema.model_dump.return_value = {'id': 1, 'name': 'Parent'}

        child_1 = Mock()
        child_1.traverse_to_dict.return_value = {'model_2': [{'id': 2, 'name': 'child_1'}]}

        child_2 = Mock()
        child_2.traverse_to_dict.return_value = {'model_2': [{'id': 2, 'name': 'child_2'}]}

        self.tree.children = [child_1, child_2]
        result = self.tree.traverse_to_dict()

        expected = {
            'model_1': [{
                'id': 1,
                'name': 'Parent',
                'model_2': [
                    {'model_2': [{'id': 2, 'name': 'child_1'}]},
                    {'model_2': [{'id': 2, 'name': 'child_2'}]}
                ]
            }]
        }
        self.assertEqual(result, expected)

    def test_traverse_to_dict_and_update_deleted_no_children(self):
        """
        Test traverse_to_dict_and_update_deleted when there are no children.
        """
        # Setup
        self.mock_model.to_str_plural.return_value = 'models'
        self.mock_record_map.model = self.mock_model
        self.mock_record_map.schema = Mock()
        self.mock_record_map.schema.model_dump.return_value = {'id': 1, 'name': 'Test', 'deleted': False}
        deleted_update = True

        # Call method
        result = self.tree.traverse_to_dict_and_update_deleted(deleted_update)

        # Expected result
        expected = {
            'models': [{
                'id': 1,
                'name': 'Test',
                'deleted': True  # Updated to True
            }]
        }

        # Assertions
        self.assertEqual(result, expected)
        self.mock_record_map.check_schema_presence.assert_called_once_with(schema_type="get")

    def test_traverse_to_dict_and_update_deleted_with_children(self):
        """
        Test traverse_to_dict_and_update_deleted when there are children.
        """
        # Setup parent node
        self.mock_model.to_str_plural.return_value = 'parents'
        self.mock_model.get_child_model.return_value.to_str_plural.return_value = 'children'
        self.mock_record_map.model = self.mock_model
        self.mock_record_map.schema = Mock()
        self.mock_record_map.schema.model_dump.return_value = {'id': 1, 'name': 'Parent', 'deleted': False}

        # Setup child node
        child_record_map = Mock()
        child_model = Mock()
        child_model.to_str_plural.return_value = 'children'
        child_model.get_child_model.return_value.to_str_plural.return_value = 'grandchildren'
        child_record_map.model = child_model
        child_record_map.schema = Mock()
        child_record_map.schema.model_dump.return_value = {'id': 2, 'name': 'Child', 'deleted': False}

        child_tree = RecordMapTree(child_record_map)
        self.tree.children = [child_tree]

        deleted_update = True

        # Call method
        result = self.tree.traverse_to_dict_and_update_deleted(deleted_update)

        # Expected result
        expected = {
            'parents': [{
                'id': 1,
                'name': 'Parent',
                'deleted': True,  # Updated to True
                'children': [{
                    'children': [{
                        'id': 2,
                        'name': 'Child',
                        'deleted': True  # Updated to True
                    }]
                }]
            }]
        }

        # Assertions
        self.assertEqual(result, expected)
        self.mock_record_map.check_schema_presence.assert_called_once_with(schema_type="get")
        child_record_map.check_schema_presence.assert_called_once_with(schema_type="get")

    def test_traverse_to_dict_and_update_deleted_site_model(self):
        """
        Test traverse_to_dict_and_update_deleted when the model is ModelType.SITE.
        The 'deleted' field should not be updated for SITE models.
        """
        # Setup
        self.mock_model.to_str_plural.return_value = 'sites'
        self.mock_record_map.model = ModelType.SITE
        self.mock_record_map.schema = Mock()
        self.mock_record_map.schema.model_dump.return_value = {'id': 1, 'name': 'Site'}

        deleted_update = True

        # Call method
        result = self.tree.traverse_to_dict_and_update_deleted(deleted_update)

        # Expected result
        expected = {
            'sites': [{
                'id': 1,
                'name': 'Site'
                # 'deleted' field should not be added or updated
            }]
        }

        # Assertions
        self.assertEqual(result, expected)
        self.mock_record_map.check_schema_presence.assert_called_once_with(schema_type="get")


if __name__ == '__main__':
    unittest.main()