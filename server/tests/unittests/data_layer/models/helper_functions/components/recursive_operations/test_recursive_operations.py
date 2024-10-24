import unittest
from unittest.mock import MagicMock, patch, ANY
from data_layer.record_map.record_map_tree import RecordMapTree
from data_layer.models.helper_functions.components.recursive_operations.recursive_operations import RecursiveOperations
from data_layer.models.helper_functions.components.core_models.model_mapping import ModelType
from data_layer.models.helper_functions.components.recursive_operations.recursive_operation_type import RecursiveOperationType


class TestRecursiveOperations(unittest.TestCase):
    @patch("data_layer.models.helper_functions.components.core_models.base_dal.dal")
    def setUp(self, mock_dal):
        self.model = MagicMock()
        self.user_id = 1
        self.recursive_ops = RecursiveOperations(model="site", operation_type="GET_RECURSIVE",
                                                 user_id=self.user_id, conditions=[("deleted", False)])

    @patch("data_layer.models.helper_functions.components.core_models.base_dal.dal")
    def test_init(self, mock_dal):
        expected_conditions = [("deleted", False), ("user_id", 1)]

        self.assertEqual(self.recursive_ops.operation_type, RecursiveOperationType.GetRecursive)
        self.assertEqual(self.recursive_ops.user_id, self.user_id)
        self.assertEqual(self.recursive_ops.core_conditions, expected_conditions)
        self.assertIsNone(self.recursive_ops.desired_fields)
        self.assertIsNone(self.recursive_ops.break_point)

        set_recursive_ops = RecursiveOperations(model="site", operation_type="set_deleted_recursive",
                                                user_id=self.user_id, break_point="site")
        self.assertEqual(set_recursive_ops.operation_type, RecursiveOperationType.SetDeletedRecursive)
        self.assertEqual(set_recursive_ops.break_point.to_str(), "site")
        self.assertEqual(set_recursive_ops.core_conditions, [('user_id', 1)])
        self.assertEqual(set_recursive_ops.desired_fields, ["uuid", "user_id", "children", "deleted"])

    def test_set_conditions_get_call_site_model(self):
        # Set up
        self.recursive_ops.core_conditions = [("deleted", False), ("user_id", self.user_id)]
        self.recursive_ops.model = ModelType.SITE
        uuid = "test_uuid"

        # Call the method
        self.recursive_ops.set_conditions_get_call(uuid=uuid)

        # Expected conditions (without "deleted" for SITE model)
        expected_conditions = [("user_id", self.user_id), ("uuid", uuid)]
        self.assertEqual(self.recursive_ops.temp_conditions, expected_conditions)

    def test_set_conditions_get_call_non_site_model(self):
        # Set up
        self.recursive_ops.core_conditions = [("deleted", False), ("user_id", self.user_id)]
        self.recursive_ops.model = ModelType.PAGE  # Assuming PAGE is another model type
        uuid = "test_uuid"

        # Call the method
        self.recursive_ops.set_conditions_get_call(uuid=uuid)

        # Expected conditions (includes "deleted" for non-SITE model)
        expected_conditions = [("deleted", False), ("user_id", self.user_id), ("uuid", uuid)]
        self.assertEqual(self.recursive_ops.temp_conditions, expected_conditions)

    def test_set_conditions_pre_get_children_site_model(self):
        # Set up
        self.recursive_ops.core_conditions = [("deleted", False), ("user_id", self.user_id), ("another_field", "value")]
        self.recursive_ops.model = ModelType.SITE

        # Call the method
        self.recursive_ops.set_conditions_pre_get_children()

        # Expected conditions (without "deleted" and "user_id" for SITE model)
        expected_conditions = [("another_field", "value")]
        self.assertEqual(self.recursive_ops.temp_conditions, expected_conditions)

    def test_set_conditions_pre_get_children_non_site_model(self):
        # Set up
        self.recursive_ops.core_conditions = [("deleted", False), ("user_id", self.user_id), ("another_field", "value")]
        self.recursive_ops.model = ModelType.PAGE  # Assuming PAGE is another model type

        # Call the method
        self.recursive_ops.set_conditions_pre_get_children()

        # Expected conditions (without "user_id" for non-SITE model)
        expected_conditions = [("deleted", False), ("another_field", "value")]
        self.assertEqual(self.recursive_ops.temp_conditions, expected_conditions)

    @patch.object(RecursiveOperations, 'get_children')
    @patch.object(RecursiveOperations, 'get_desired_fields_by_user_id_and_uuid')
    @patch.object(RecursiveOperations, 'set_conditions_get_call')
    @patch.object(RecursiveOperations, 'set_conditions_pre_get_children')
    @patch("data_layer.models.helper_functions.components.recursive_operations.recursive_operations.RecordMapTree")
    def test_get_root_node_set_operation(self, mock_rmt, mock_set_conditions_pre_get_children, mock_set_conditions, mock_get_desired_fields,
                                         mock_get_children):
        # Set up
        self.recursive_ops.operation_type = RecursiveOperationType.SetDeletedRecursive
        self.recursive_ops.desired_fields = ["uuid", "user_id", "children", "deleted"]

        mock_rmt_obj = MagicMock()
        mock_rmt.return_value = mock_rmt_obj

        # Mock return values
        mock_rmap = MagicMock()
        mock_rmap.schema.children = ["child1", "child2"]
        mock_get_desired_fields.return_value = mock_rmap
        mock_get_children.return_value = [MagicMock(), MagicMock()]

        # Call the method under test
        result = self.recursive_ops.get_root_node(uuid="test_uuid")

        # Assertions
        mock_set_conditions.assert_called_once_with(uuid="test_uuid")
        mock_set_conditions_pre_get_children.assert_called_once()
        mock_get_desired_fields.assert_called_once_with(
            conditions=self.recursive_ops.temp_conditions,
            recursive=True,
            desired_fields=self.recursive_ops.desired_fields
        )
        mock_get_children.assert_called_once_with(
            user_id=self.user_id,
            parent_uuids=mock_rmap.schema.children,
            conditions=self.recursive_ops.temp_conditions,
            desired_fields=self.recursive_ops.desired_fields
        )
        mock_rmt.assert_called_once_with(record_map=mock_rmap)
        self.assertEqual(result, mock_rmt_obj)
        mock_rmt_obj.populate_children.assert_called_once_with(child_record_maps=mock_get_children.return_value)

    @patch.object(RecursiveOperations, 'get_children')
    @patch.object(RecursiveOperations, 'get_one_by_conditions')
    @patch.object(RecursiveOperations, 'set_conditions_get_call')
    @patch.object(RecursiveOperations, 'set_conditions_pre_get_children')
    @patch("data_layer.models.helper_functions.components.recursive_operations.recursive_operations.RecordMapTree")
    def test_get_root_node_get_operation(self, mock_rmt, mock_set_conditions_pre_get_children, mock_set_conditions, mock_get_one_by_conditions,
                                         mock_get_children):
        # Set up
        self.recursive_ops.operation_type = RecursiveOperationType.GetRecursive
        self.recursive_ops.desired_fields = None

        mock_rmt_obj = MagicMock()
        mock_rmt.return_value = mock_rmt_obj

        # Mock return values
        mock_rmap = MagicMock()
        mock_rmap.schema.children = ["child1", "child2"]
        mock_get_one_by_conditions.return_value = mock_rmap
        mock_get_children.return_value = [MagicMock(), MagicMock()]

        # Call the method under test
        result = self.recursive_ops.get_root_node(uuid="test_uuid")

        # Assertions
        mock_set_conditions.assert_called_once_with(uuid="test_uuid")
        mock_set_conditions_pre_get_children.assert_called_once()
        mock_get_one_by_conditions.assert_called_once_with(
            conditions=self.recursive_ops.temp_conditions
        )
        mock_get_children.assert_called_once_with(
            user_id=self.user_id,
            parent_uuids=mock_rmap.schema.children,
            conditions=self.recursive_ops.temp_conditions,
            desired_fields=self.recursive_ops.desired_fields  # Should be None
        )
        mock_rmt.assert_called_once_with(record_map=mock_rmap)
        self.assertEqual(result, mock_rmt_obj)
        mock_rmt_obj.populate_children.assert_called_once_with(child_record_maps=mock_get_children.return_value)

    @patch.object(RecursiveOperations, 'get_children')
    @patch.object(RecursiveOperations, 'set_conditions_pre_get_children')
    def test_recursive_function(self, mock_set_conditions, mock_get_children):
        # Create mock RecordMapTrees
        child_record_map_tree = MagicMock()
        child_record_map_tree.schema.children = ["child_uuid_1", "child_uuid_2"]
        child_record_map_tree.children = []

        record_map_tree = MagicMock()
        record_map_tree.children = [child_record_map_tree]

        # Set return value for get_children
        mock_get_children.return_value = [MagicMock(), MagicMock()]

        # Call the method under test
        result = self.recursive_ops.recursive_function(record_map_trees=[record_map_tree])

        # Assertions
        mock_set_conditions.assert_called_once()
        mock_get_children.assert_called_once_with(
            user_id=self.user_id,
            parent_uuids=child_record_map_tree.schema.children,
            conditions=self.recursive_ops.temp_conditions,
            desired_fields=self.recursive_ops.desired_fields
        )
        # Check that child.populate_children was called
        child_record_map_tree.populate_children.assert_called_once_with(
            child_record_maps=mock_get_children.return_value
        )
        # Check result
        child_record_map_tree.populate_children.assert_called_once_with(child_record_maps=mock_get_children.return_value)
        self.assertEqual(result, [child_record_map_tree])

    @patch.object(RecursiveOperations, 'recursive_function')
    @patch.object(RecursiveOperations, 'get_root_node')
    @patch("data_layer.models.helper_functions.components.recursive_operations.recursive_operations.ModelType")
    def test_recursively_build_tree_no_break_point(self, mock_model_type, mock_get_root_node,
                                                   mock_recursive_function):
        """
        Test when there is no break point and the loop runs until recursive_function returns an empty list.
        """
        # Setup
        mock_root_tree = MagicMock()
        mock_get_root_node.return_value = mock_root_tree

        # Simulate recursive_function returning a non-empty list first, then empty list to end loop
        mock_recursive_function.side_effect = [
            [MagicMock()],  # First iteration
            []  # Second iteration ends the loop
        ]

        # Call the method under test
        result = self.recursive_ops.recursively_build_tree(uuid="test_uuid")

        # Assertions
        mock_get_root_node.assert_called_once_with(uuid="test_uuid")
        self.assertEqual(mock_recursive_function.call_count, 2)
        self.assertEqual(result, mock_root_tree)

    @patch.object(RecursiveOperations, 'recursive_function')
    @patch.object(RecursiveOperations, 'get_root_node')
    @patch.object(ModelType, 'get_child_model')
    def test_recursively_build_tree_with_break_point(self, mock_get_child_model, mock_get_root_node,
                                                     mock_recursive_function):
        """
        Test when a break point is provided and the loop breaks upon reaching it.
        """
        # Setup
        self.recursive_ops.break_point = ModelType.PAGE  # Assume PAGE is a valid model type

        mock_root_tree = MagicMock()
        mock_get_root_node.return_value = mock_root_tree

        # Simulate recursive_function returning a non-empty list to continue the loop
        mock_recursive_function.return_value = [MagicMock()]

        # Mock get_child_model to return models, ending with the break point
        mock_get_child_model.side_effect = [
            ModelType.SITE,  # First call
            ModelType.PAGE  # Second call, matches break_point
        ]

        # Call the method under test
        result = self.recursive_ops.recursively_build_tree(uuid="test_uuid")

        # Assertions
        mock_get_root_node.assert_called_once_with(uuid="test_uuid")
        mock_recursive_function.assert_called_once_with(record_map_trees=[mock_root_tree])
        self.assertEqual(result, mock_root_tree)
        # Verify that the loop exited after reaching the break point
        self.assertEqual(self.recursive_ops.model, ModelType.PAGE)


if __name__ == '__main__':
    unittest.main()