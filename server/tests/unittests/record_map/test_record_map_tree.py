from server.tests.unittests.base_test import BaseTestCase
import unittest
from unittest.mock import Mock, patch
from data_layer.record_map.record_map import RecordMap
from data_layer.record_map.record_map_tree import RecordMapTree


class TestRecordMapTree(BaseTestCase):

    @patch("record_map.record_map.RecordMap")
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

    @patch('record_map.record_map_tree.RecordMapTree')
    def test_populate_children(self, mock_record_map_tree):
        child_record_maps = [Mock(spec=RecordMap) for _ in range(3)]
        result = self.tree.populate_children(child_record_maps)
        self.assertEqual(result, self.tree)
        self.assertEqual(len(self.tree.children), 3)
        self.assertEqual(mock_record_map_tree.call_count, 3)

    def test_traverse_to_dict_no_children(self):
        self.mock_model.to_str_plural.return_value = 'model_1'
        self.mock_record_map.data = {'id': 1, 'name': 'Test'}

        result = self.tree.traverse_to_dict()

        expected = {'model_1': [{'id': 1, 'name': 'Test'}]}
        self.assertEqual(result, expected)

    def test_traverse_to_dict_with_children(self):
        self.mock_model.to_str_plural.return_value = 'model_1'
        self.mock_model.get_child_model.return_value.to_str_plural.return_value = 'model_2'
        self.mock_record_map.data = {'id': 1, 'name': 'Parent'}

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


if __name__ == '__main__':
    unittest.main()