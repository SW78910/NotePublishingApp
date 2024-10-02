import unittest
from unittest.mock import MagicMock, call, patch
from data_layer.record_map.record_map_tree import RecordMapTree
from data_layer.models.helper_functions.components.recursive_operations import RecursiveOperations
from data_layer.models.helper_functions.components.model_mapping import ModelType
from data_layer.models.helper_functions.components.recursive_operation_type import RecursiveOperationType


class TestRecursiveOperations(unittest.TestCase):
    @patch("data_layer.models.helper_functions.components.base_dal.dal")
    def setUp(self, mock_dal):
        self.model = MagicMock()
        self.user_id = 1
        self.recursive_ops = RecursiveOperations(model="site", operation_type="GET_RECURSIVE", user_id=self.user_id)

    @patch("data_layer.models.helper_functions.components.base_dal.dal")
    def test_init(self, mock_dal):
        self.assertEqual(self.recursive_ops.operation_type, RecursiveOperationType.GetRecursive)
        self.assertEqual(self.recursive_ops.user_id, self.user_id)
        self.assertFalse(self.recursive_ops.check_deleted)
        self.assertIsNone(self.recursive_ops.desired_fields)
        self.assertIsNone(self.recursive_ops.break_point)

        set_recursive_ops = RecursiveOperations(model="site", operation_type="SET",
                                                user_id=self.user_id, break_point="site")
        self.assertEqual(set_recursive_ops.operation_type, RecursiveOperationType.SetRecursive)
        self.assertTrue(set_recursive_ops.check_deleted)
        self.assertEqual(self.recursive_ops.break_point.value, "SITE")
        self.assertEqual(set_recursive_ops.desired_fields, ["uuid", "user_id", "children", "deleted"])

    @patch("data_layer.models.helper_functions.components.base_dal.dal")
    @patch("data_layer.models.helper_functions.components.recursive_operations.BaseComponentsDAL")
    def test_get_root_node_get_recursive(self, mock_base_dal, mock_dal):
        mock_rmap = MagicMock()
        mock_rmap.schema.children = ["child1", "child2"]
        mock_base_dal.get_by_conditions.return_value = mock_rmap
        mock_base_dal.get_children.return_value = [MagicMock(), MagicMock()]

        result = self.recursive_ops.get_root_node(uuid="test_uuid")

        self.assertIsInstance(result, RecordMapTree)
        mock_base_dal.get_by_conditions.assert_called_once_with(
            uuid="test_uuid", user_id=self.user_id, check_deleted=False
        )
        mock_base_dal.get_children.assert_called_once_with(
            user_id=self.user_id, parent_uuids=["child1", "child2"], check_deleted=False, desired_fields=None
        )

    def test_get_root_node_set_recursive(self):
        uuid = "test_uuid"
        self.recursive_ops.operation_type = RecursiveOperationType.SetRecursive
        mock_record_map = MagicMock()
        mock_record_map.schema.children = ["child1", "child2"]
        self.recursive_ops.get_desired_fields_by_user_id_and_uuid.return_value = mock_record_map
        self.recursive_ops.get_children.return_value = [MagicMock(), MagicMock()]

        result = self.recursive_ops.get_root_node(uuid)

        self.assertIsInstance(result, RecordMapTree)
        self.recursive_ops.get_desired_fields_by_user_id_and_uuid.assert_called_once_with(
            uuid=uuid, user_id=self.user_id, check_deleted=True,
            desired_fields=["uuid", "user_id", "children", "deleted"]
        )
        self.recursive_ops.get_children.assert_called_once_with(
            user_id=self.user_id, parent_uuids=["child1", "child2"], check_deleted=True,
            desired_fields=["uuid", "user_id", "children", "deleted"]
        )

    def test_recursive_function(self):
        mock_tree1 = MagicMock()
        mock_tree2 = MagicMock()
        mock_child1 = MagicMock()
        mock_child2 = MagicMock()
        mock_tree1.children = [mock_child1]
        mock_tree2.children = [mock_child2]
        mock_child1.schema.children = ["grandchild1"]
        mock_child2.schema.children = ["grandchild2"]

        self.recursive_ops.get_children.side_effect = [[MagicMock()], [MagicMock()]]

        result = self.recursive_ops.recursive_function([mock_tree1, mock_tree2])

        self.assertEqual(len(result), 2)
        self.recursive_ops.get_children.assert_any_call(
            user_id=self.user_id, parent_uuids=["grandchild1"], check_deleted=False, desired_fields=None
        )
        self.recursive_ops.get_children.assert_any_call(
            user_id=self.user_id, parent_uuids=["grandchild2"], check_deleted=False, desired_fields=None
        )

    @patch.object(RecursiveOperations, 'get_root_node')
    @patch.object(RecursiveOperations, 'recursive_function')
    def test_recursively_build_tree(self, mock_recursive_function, mock_get_root_node):
        uuid = "test_uuid"
        mock_root_tree = MagicMock()
        mock_get_root_node.return_value = mock_root_tree
        mock_recursive_function.side_effect = [[MagicMock()], []]

        result = self.recursive_ops.recursively_build_tree(uuid)

        self.assertEqual(result, mock_root_tree)
        mock_get_root_node.assert_called_once_with(uuid=uuid)
        self.assertEqual(mock_recursive_function.call_count, 2)

    @patch.object(RecursiveOperations, 'get_root_node')
    @patch.object(RecursiveOperations, 'recursive_function')
    def test_recursively_build_tree_with_break_point(self, mock_recursive_function, mock_get_root_node):
        uuid = "test_uuid"
        mock_root_tree = MagicMock()
        mock_get_root_node.return_value = mock_root_tree
        mock_recursive_function.return_value = [MagicMock()]

        self.recursive_ops.break_point = ModelType.CARD
        self.recursive_ops.model = ModelType.SITE

        result = self.recursive_ops.recursively_build_tree(uuid)

        self.assertEqual(result, mock_root_tree)
        mock_get_root_node.assert_called_once_with(uuid=uuid)
        self.assertEqual(mock_recursive_function.call_count, 2)  # Once for SITE->PAGE, once for PAGE->CARD
        self.assertEqual(self.recursive_ops.model, ModelType.CARD)


if __name__ == '__main__':
    unittest.main()