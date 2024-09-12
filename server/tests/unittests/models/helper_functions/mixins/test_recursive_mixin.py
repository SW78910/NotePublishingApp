from server.tests.unittests.base_test import BaseTestCase
import unittest
from unittest.mock import patch, MagicMock, call
from record_map.record_map_tree import RecordMapTree
from models.helper_functions.mixins.recursive_mixin import RecursiveMixin
from models.helper_functions.model_mapping import ModelType


class TestRecursiveMixin(BaseTestCase):
    def setUp(self):
        self.mixin = RecursiveMixin()
        self.mixin.model = MagicMock()
        self.mixin.get_by_uuid = MagicMock()

    def test_desired_fields_error_handling(self):
        # Test with valid input
        valid_fields = {
            "block": ["uuid", "children", "content"],
            "card": ["uuid", "children", "title"]
        }
        self.assertIsNone(self.mixin.desired_fields_error_handling(valid_fields))

        # Test with missing children
        invalid_fields = {
            "block": ["uuid", "content"]
        }
        with self.assertRaises(ValueError):
            self.mixin.desired_fields_error_handling(invalid_fields)

        # Test with invalid field type
        invalid_fields = {
            "invalid_type": ["uuid", "children"]
        }
        with self.assertRaises(ValueError):
            self.mixin.desired_fields_error_handling(invalid_fields)

    def test_get_record_maps_for_rmt(self):
        mock_rmt = MagicMock()
        mock_rmt.record_map.data = {'children': ['child1', 'child2']}

        mock_child_rm = MagicMock()
        self.mixin.get_by_uuid.return_value = mock_child_rm

        conditions = [('field', 'value')]
        desired_fields = ['field1', 'field2']

        result = self.mixin.get_record_maps_for_rmt(mock_rmt, conditions, desired_fields)

        self.assertEqual(result, mock_rmt)
        self.assertEqual(self.mixin.get_by_uuid.call_count, 2)
        self.mixin.get_by_uuid.assert_any_call(uuid='child1', conditions=conditions, desired_fields=desired_fields)
        self.mixin.get_by_uuid.assert_any_call(uuid='child2', conditions=conditions, desired_fields=desired_fields)

    def test_get_root_node(self):
        mock_record_map = MagicMock()
        self.mixin.get_by_uuid.return_value = mock_record_map
        mock_record_map.data = {'children': ['child1', 'child2']}

        result = self.mixin.get_root_node("test_uuid", [], ["field1", "field2"])

        self.assertIsInstance(result, RecordMapTree)
        expected_calls = [
            call(uuid="test_uuid", conditions=[], desired_fields=["field1", "field2"]),
            call(uuid="child1", conditions=[], desired_fields=["field1", "field2"]),
            call(uuid="child2", conditions=[], desired_fields=["field1", "field2"])
        ]
        self.mixin.get_by_uuid.assert_has_calls(expected_calls)

    def test_recursive_function(self):
        mock_tree = MagicMock()
        mock_tree.children = [MagicMock(), MagicMock()]
        mock_child_rmt = MagicMock()
        self.mixin.get_record_maps_for_rmt = MagicMock(return_value=mock_child_rmt)

        conditions = [('field', 'value')]
        desired_fields = ['field1', 'field2']

        result = self.mixin.recursive_function([mock_tree], conditions, desired_fields)

        self.assertEqual(len(result), 2)
        self.assertEqual(self.mixin.get_record_maps_for_rmt.call_count, 2)
        for child in mock_tree.children:
            self.mixin.get_record_maps_for_rmt.assert_any_call(record_map_tree=child, conditions=conditions,
                                                               desired_fields=desired_fields)

    def test_recursively_build_tree_basic(self):
        self.mixin.model.to_str.return_value = "page"
        child_model = MagicMock()
        self.mixin.model.get_child_model.return_value = child_model
        child_model.to_str.return_value = "card"
        mock_root_tree = MagicMock()
        self.mixin.get_root_node = MagicMock(return_value=mock_root_tree)
        self.mixin.recursive_function = MagicMock(return_value=[])

        desired_fields = {
            "card": ["uuid", "children", "title"],
            "page": ["uuid", "children"],
        }

        result = self.mixin.recursively_build_tree("test_uuid", [], desired_fields)

        self.mixin.get_root_node.assert_called_once_with(
            uuid="test_uuid",
            conditions=[],
            desired_fields=["uuid", "children"]
        )
        self.mixin.recursive_function.assert_called_once()
        self.assertEqual(result, mock_root_tree)

    def test_recursively_build_tree_deeper(self):
        self.mixin.model.to_str.return_value = "site"

        page_model = MagicMock()
        card_model = MagicMock()
        page_model.to_str.return_value = "page"
        card_model.to_str.return_value = "card"
        self.mixin.model.get_child_model.return_value = page_model
        page_model.get_child_model.return_value = card_model

        mock_root_tree = MagicMock()
        mock_page_tree = MagicMock()
        self.mixin.get_root_node = MagicMock(return_value=mock_root_tree)
        self.mixin.recursive_function = MagicMock(side_effect=[[mock_page_tree], []])

        desired_fields = {
            "site": ["uuid", "children"],
            "page": ["uuid", "children", "title"],
            "card": ["uuid", "children", "title"],
        }

        result = self.mixin.recursively_build_tree("test_uuid", [], desired_fields)

        self.mixin.get_root_node.assert_called_once_with(
            uuid="test_uuid",
            conditions=[],
            desired_fields=["uuid", "children"]
        )
        self.assertEqual(self.mixin.recursive_function.call_count, 2)
        self.mixin.recursive_function.assert_any_call([mock_root_tree], conditions=[],
                                                      desired_fields=["uuid", "children", "title"])
        self.mixin.recursive_function.assert_any_call([mock_page_tree], conditions=[],
                                                      desired_fields=["uuid", "children", "title"])
        self.assertEqual(result, mock_root_tree)

    def test_recursively_build_tree_break_point(self):
        self.mixin.model.to_str.return_value = "site"
        page_model = MagicMock()
        card_model = MagicMock()
        page_model.to_str.return_value = "page"
        card_model.to_str.return_value = "card"
        self.mixin.model.get_child_model.return_value = page_model
        page_model.get_child_model.return_value = card_model

        mock_root_tree = MagicMock()
        mock_page_tree = MagicMock()
        self.mixin.get_root_node = MagicMock(return_value=mock_root_tree)
        self.mixin.recursive_function = MagicMock(return_value=[mock_page_tree])

        desired_fields = {
            "site": ["uuid", "children"],
            "page": ["uuid", "children", "page"],
            "card": ["uuid", "children", "title"],
        }

        break_point = MagicMock()
        break_point.value = card_model

        result = self.mixin.recursively_build_tree("test_uuid", [], desired_fields, break_point)

        self.mixin.get_root_node.assert_called_once_with(
            uuid="test_uuid",
            conditions=[],
            desired_fields=["uuid", "children"]
        )
        self.mixin.recursive_function.assert_called_once_with([mock_root_tree], conditions=[],
                                                              desired_fields=["uuid", "children", "page"])
        self.assertEqual(result, mock_root_tree)
        self.assertEqual(self.mixin.model, card_model)


if __name__ == '__main__':
    unittest.main()