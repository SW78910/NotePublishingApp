import unittest
from unittest.mock import patch, Mock, call
from data_layer.transactions.operations import (
    SetOperation, ListInsertOperation, ListRemoveOperation, CreateOperation,
    SetDeletedRecursiveOperation, HardDeleteOperation, OperationVariants
)
from data_layer.record_map.record_map_tree import RecordMapTree
from data_layer.transactions.transaction_manager import TransactionsPost
from data_layer.transactions.operations import ChildCreateOperation
from data_layer.schemas.components.models.models import UpdateSiteSchema, CreateSiteSchema
from data_layer.schemas.components.properties.site_properties import SiteProperties
from data_layer.schemas.components.properties.rich_text import RichTextObject


class TestTransactionsPost(unittest.TestCase):

    def setUp(self):
        self.mock_db = Mock()
        self.mock_recursive_operations = Mock()
        self.valid_rich_text = RichTextObject(
            rich_text_type="text",
            text={"content": "old_value"},
            annotations={"bold": True, "italics": False, "underline": True, "text_size": 12}
        )
        property_data = {
            "rich_text": self.valid_rich_text
        }
        self.site_properties = SiteProperties(title=property_data, bio=property_data)

    def test_traverse_nested_structures(self):
        # Set up operation with a nested key path
        operation = SetOperation(
            table="test_table",
            uuid="12345",
            user_id=1,  # Added user_id as it's required for SetOperation
            key=["level1", "level2", "level3"],
            value="new_value",
            type=OperationVariants.Set
        )
        transaction = TransactionsPost(operation=operation)

        # Case 1: Traverse existing structure
        current_data = {"level1": {"level2": {"level3": "existing_value"}}}
        result = transaction.traverse_nested_structures(current_data)
        self.assertEqual(result, {"level3": "existing_value"})

        # Case 2: Attempt to traverse missing structure
        current_data = {"level1": {}}
        expected_error_message = (
            "'Expected key level2 not found in the nested structure current_data when "
            "doing operation set on the test_table table.'"
        )
        with self.assertRaises(KeyError) as context:
            transaction.traverse_nested_structures(current_data)
        self.assertEqual(str(context.exception), expected_error_message)

        # Case 3: Attempt to traverse completely missing structure
        current_data = {}
        expected_error_message = (
            "'Expected key level1 not found in the nested structure current_data when "
            "doing operation set on the test_table table.'"
        )
        with self.assertRaises(KeyError) as context:
            transaction.traverse_nested_structures(current_data)
        self.assertEqual(str(context.exception), expected_error_message)

    def test_recursively_soft_delete(self):
        def create_mock_record_map_tree(uuid, user_id):
            mock_tree = Mock(spec=RecordMapTree)
            mock_tree.record_map = Mock()
            mock_tree.record_map.schema = Mock()
            mock_tree.record_map.schema.uuid = uuid
            mock_tree.record_map.schema.user_id = user_id
            mock_tree.record_map.schema.deleted = None  # Initial value
            mock_tree.children = []
            return mock_tree

        # Create mock tree nodes
        mock_root = create_mock_record_map_tree("root_uuid", 1)
        mock_child1 = create_mock_record_map_tree("child1_uuid", 1)
        mock_child2 = create_mock_record_map_tree("child2_uuid", 1)
        mock_grandchild = create_mock_record_map_tree("grandchild_uuid", 1)

        # Set up the tree structure
        mock_root.children = [mock_child1, mock_child2]
        mock_child1.children = [mock_grandchild]
        mock_child2.children = []
        mock_grandchild.children = []

        # Mock the RecursiveOperations instance
        mock_recursive_dal = Mock()
        # Set up return values for update_from_record_map
        mock_recursive_dal.update_from_record_map.side_effect = [True, True, True]

        # Create TransactionsPost instance and call the method
        transaction = TransactionsPost(Mock())  # Mock operation

        # Call recursively_soft_delete with set_deleted=True
        transaction.recursively_soft_delete(
            record_map_tree=mock_root,
            recursive_dal=mock_recursive_dal,
            set_deleted=True
        )

        # Check that 'deleted' attribute was set to True for each child node
        self.assertEqual(mock_child1.record_map.schema.deleted, True)
        self.assertEqual(mock_child2.record_map.schema.deleted, True)
        self.assertEqual(mock_grandchild.record_map.schema.deleted, True)

        # Check that update_from_record_map was called for each node in expected order
        expected_calls = [
            call(record_map=mock_child1.record_map, commit=False, return_get=False),
            call(record_map=mock_grandchild.record_map, commit=False, return_get=False),
            call(record_map=mock_child2.record_map, commit=False, return_get=False)
        ]
        # Verify that update_from_record_map was called with expected calls, in order
        self.assertEqual(mock_recursive_dal.update_from_record_map.call_args_list, expected_calls)

        # Check the number of calls to update_from_record_map
        self.assertEqual(mock_recursive_dal.update_from_record_map.call_count, 3)

    @patch("data_layer.transactions.transactions_post.RecursiveOperations")
    def test_recursively_hard_delete(self, mock_recursive_operations):
        def create_mock_record_map_tree(uuid, user_id):
            mock_tree = Mock(spec=RecordMapTree)
            mock_tree.record_map = Mock()
            mock_tree.record_map.schema = Mock()
            mock_tree.record_map.schema.uuid = uuid
            mock_tree.record_map.schema.user_id = user_id
            mock_tree.children = []
            return mock_tree

        mock_root = create_mock_record_map_tree("root_uuid", 1)
        mock_child1 = create_mock_record_map_tree("child1_uuid", 1)
        mock_child2 = create_mock_record_map_tree("child2_uuid", 1)
        mock_grandchild = create_mock_record_map_tree("grandchild_uuid", 1)

        # Set up the tree structure
        mock_root.children = [mock_child1, mock_child2]
        mock_child1.children = [mock_grandchild]
        mock_child2.children = []
        mock_grandchild.children = []

        # Set up return values for delete
        mock_recursive_operations.delete.side_effect = [True, True, True]

        # Create TransactionsPost instance and call the method
        transaction = TransactionsPost(Mock())  # Mock operation
        transaction.recursively_hard_delete(mock_root, mock_recursive_operations)

        # Check that delete was called for each node
        mock_recursive_operations.delete.assert_has_calls([
            call(uuid="child1_uuid", user_id=1, commit=False),
            call(uuid="grandchild_uuid", user_id=1, commit=False),
            call(uuid="child2_uuid", user_id=1, commit=False)
        ])

        # Check the number of calls to delete
        self.assertEqual(mock_recursive_operations.delete.call_count, 3)

        # Verify that the recursive call happened for child1 and grandchild
        self.assertEqual(len(mock_recursive_operations.delete.mock_calls), 3)

    @patch('data_layer.transactions.transactions_post.BaseComponentsDAL')
    def test_apply_set_operation(self, mock_base_components_dal):
        # Test Case 1 - Valid Test Case
        update_schema = UpdateSiteSchema(
            uuid="1234",
            user_id=1,
            properties=self.site_properties
        )

        mock_record_map = Mock()
        mock_record_map.schema = update_schema

        self.mock_db.get_desired_fields_by_user_id_and_uuid.return_value = mock_record_map
        mock_base_components_dal.return_value = self.mock_db
        operation = SetOperation(
            table="test_table",
            uuid="12345",
            user_id=1,
            key=["properties", "bio", "rich_text", "text", "content"],
            value="new_value",
            type=OperationVariants.Set
        )

        transaction = TransactionsPost(operation)
        result = transaction.apply_operation()

        self.mock_db.get_desired_fields_by_user_id_and_uuid.assert_called_once_with(
            conditions=[('user_id', 1), ('uuid', '12345')],
            desired_fields=['user_id', 'uuid', 'properties'])
        self.assertEqual(mock_record_map.schema.properties["bio"]["rich_text"]["text"]["content"], "new_value")
        self.mock_db.update_from_record_map.assert_called_once_with(mock_record_map)
        self.assertEqual(result, self.mock_db.update_from_record_map.return_value)

    @patch('data_layer.transactions.transactions_post.TransactionsPost.traverse_nested_structures')
    @patch('data_layer.transactions.transactions_post.BaseComponentsDAL')
    def test_apply_set_operation_on_list(self, mock_base_components_dal, mock_traverse):
        mock_db = Mock()
        mock_base_components_dal.return_value = mock_db
        mock_record_map = Mock()
        mock_db.get_desired_fields_by_user_id_and_uuid.return_value = mock_record_map

        mock_traverse.return_value = ['item1', 'item2']
        operation = SetOperation(
            table="test_table",
            uuid="12345",
            user_id=1,
            key=["some", "nested", "key"],
            value="new_value",
            type=OperationVariants.Set
        )
        transaction = TransactionsPost(operation)

        with self.assertRaises(TypeError) as context:
            transaction.apply_operation()

        self.assertIn("Cannot set a value on a list at key 'key'", str(context.exception))
        mock_db.update_from_record_map.assert_not_called()

    @patch('data_layer.transactions.transactions_post.BaseComponentsDAL')
    def test_apply_list_insert_operation(self, mock_base_components_dal):
        update_schema = UpdateSiteSchema(
            uuid="1234",
            user_id=1,
            children=["child1", "child2"]
        )
        mock_record_map = Mock()
        mock_record_map.schema = update_schema

        self.mock_db.get_desired_fields_by_user_id_and_uuid.return_value = mock_record_map
        mock_base_components_dal.return_value = self.mock_db

        test_cases = [
            ("append", "child3", None, ["child1", "child2", "child3"]),
            ("prepend", "child0", None, ["child0", "child1", "child2"]),
            ({"before": "child2"}, "child1.5", None, ["child1", "child1.5", "child2"]),
            ({"after": "child1"}, "child1.5", None, ["child1", "child1.5", "child2"]),
        ]

        for where, value, error, expected in test_cases:
            with self.subTest(where=where, value=value):
                operation = ListInsertOperation(
                    table="test_table",
                    uuid="12345",
                    user_id=1,
                    key=["children"],
                    value=value,
                    where=where,
                    type=OperationVariants.ListInsert
                )
                transaction = TransactionsPost(operation)
                result = transaction.apply_operation()

                self.mock_db.get_desired_fields_by_user_id_and_uuid.assert_called_with(
                    conditions=[('user_id', 1), ('uuid', '12345')],
                    desired_fields=['user_id', 'uuid', 'children'])
                self.assertEqual(mock_record_map.schema.children, expected)
                self.mock_db.update_from_record_map.assert_called_with(mock_record_map)
                self.assertEqual(result, self.mock_db.update_from_record_map.return_value)

            # Reset mock_record_map for the next iteration
            mock_record_map.schema.children = ["child1", "child2"]

    @patch('data_layer.transactions.transactions_post.BaseComponentsDAL')
    @patch('data_layer.transactions.transactions_post.TransactionsPost.traverse_nested_structures')
    def test_apply_list_insert_operation_not_a_list(self, mock_traverse, mock_base_components_dal):
        mock_traverse.return_value = {"key": "some_value"}

        operation = ListInsertOperation(
            table="test_table",
            uuid="12345",
            user_id=1,
            key=["some", "nested", "key"],
            value="new_value",
            where="append",
            type=OperationVariants.ListInsert
        )

        transaction = TransactionsPost(operation)

        with self.assertRaises(ValueError) as context:
            transaction.apply_operation()

        self.assertIn("Field key is not a list", str(context.exception))
        self.mock_db.update_from_record_map.assert_not_called()

    @patch('data_layer.transactions.transactions_post.BaseComponentsDAL')
    def test_apply_list_remove_operation(self, mock_base_components_dal):
        update_schema = UpdateSiteSchema(
            uuid="1234",
            user_id=1,
            children=["child1", "child2", "child3"]
        )
        mock_record_map = Mock()
        mock_record_map.schema = update_schema
        self.mock_db.get_desired_fields_by_user_id_and_uuid.return_value = mock_record_map
        mock_base_components_dal.return_value = self.mock_db

        test_cases = [
            ("child2", None, ["child1", "child3"]),
            ("child1", None, ["child2", "child3"]),
            ("child4", ValueError, ["child1", "child2", "child3"]),
        ]

        for value, error, expected in test_cases:
            with self.subTest(value=value):
                operation = ListRemoveOperation(
                    table="test_table",
                    uuid="12345",
                    user_id=1,
                    key=["children"],
                    value=value,
                    type=OperationVariants.ListRemove
                )
                transaction = TransactionsPost(operation)

                if error:
                    with self.assertRaises(error):
                        transaction.apply_operation()
                else:
                    result = transaction.apply_operation()
                    self.mock_db.get_desired_fields_by_user_id_and_uuid.assert_called_with(
                        conditions=[('user_id', 1), ('uuid', '12345')],
                        desired_fields=['user_id', 'uuid', 'children'])
                    self.assertEqual(mock_record_map.schema.children, expected)
                    self.mock_db.update_from_record_map.assert_called_with(mock_record_map)
                    self.assertEqual(result, self.mock_db.update_from_record_map.return_value)

                # Reset mock_record_map for the next iteration
                mock_record_map.schema.children = ["child1", "child2", "child3"]

    @patch('data_layer.transactions.transactions_post.BaseComponentsDAL')
    @patch('data_layer.transactions.transactions_post.TransactionsPost.traverse_nested_structures')
    def test_apply_list_remove_operation_not_a_list(self, mock_traverse, mock_dal):
        mock_traverse.return_value = {"key": "some_value"}
        operation = ListRemoveOperation(
            table="test_table",
            uuid="12345",
            user_id=1,
            key=["some", "nested", "key"],
            value="some_value",
            type=OperationVariants.ListRemove
        )
        transaction = TransactionsPost(operation)

        with self.assertRaises(ValueError) as context:
            transaction.apply_operation()

        self.assertIn("Field key is not a list", str(context.exception))
        self.mock_db.update_from_record_map.assert_not_called()

    @patch('data_layer.transactions.transactions_post.BaseComponentsDAL')
    @patch('data_layer.transactions.transactions_post.RecordMap')
    @patch('data_layer.transactions.transactions_post.ModelType')
    @patch('data_layer.transactions.transactions_post.TransactionsPost.apply_list_insert_operation')
    def test_apply_create_operation(self, mock_apply_list_insert, mock_model_type, mock_record_map,
                                    mock_base_components_dal):
        # Create actual operations
        create_site_schema = CreateSiteSchema(
            uuid="new_site_uuid",
            user_id=1,
            children=[],
            private_url="private_url_123",
            public_url="public_url_456",
            properties=SiteProperties(
                title={"rich_text": RichTextObject(
                    rich_text_type="text",
                    text={"content": "New Site"},
                    annotations={"bold": False, "italics": False, "underline": False, "text_size": 16}
                )},
                bio={"rich_text": RichTextObject(
                    rich_text_type="text",
                    text={"content": "This is a new site"},
                    annotations={"bold": False, "italics": False, "underline": False, "text_size": 12}
                )}
            )
        )
        child_operation = ChildCreateOperation(
            table="site",
            child=create_site_schema
        )
        parent_operation = ListInsertOperation(
            table="user",
            uuid="user_uuid",
            user_id=1,
            key=["children"],
            value="new_site_uuid",
            where="append",
            type=OperationVariants.ListInsert
        )
        operation = CreateOperation(
            child=child_operation,
            parent=parent_operation
        )

        # Mock ModelType
        mock_parent_table = Mock()
        mock_parent_table.get_child_model.return_value = Mock(to_str=Mock(return_value="site"))
        mock_model_type.instantiate_enum.return_value = mock_parent_table

        # Set up mock database
        mock_base_components_dal.return_value = self.mock_db

        # Mock Record Map Setup
        mock_record_map_obj = Mock()
        mock_record_map.return_value = mock_record_map_obj

        # Create transaction and apply operation
        transaction = TransactionsPost(operation)
        result = transaction.apply_operation()

        # Assertions
        mock_record_map.assert_called_once()
        mock_record_map_obj.populate.assert_called_once_with(data=create_site_schema.model_dump(),
                                                             operation_type="create")
        self.mock_db.create.assert_called_once_with(record_map=mock_record_map_obj,
                                                    commit=False)
        mock_apply_list_insert.assert_called_once_with(operation=parent_operation)
        self.assertEqual(result, self.mock_db.create.return_value)

    @patch('data_layer.transactions.transactions_post.RecursiveOperations')
    def test_set_deleted_operation(self, mock_recursive_operations):
        mock_recursive_ops = Mock()
        mock_recursive_operations.return_value = mock_recursive_ops
        mock_rmt = Mock()
        mock_rmt.traverse_to_dict_and_update_deleted.return_value = {"mock_return": "mock"}
        mock_recursive_ops.recursively_build_tree.return_value = mock_rmt

        operation = SetDeletedRecursiveOperation(
            table="test-table",
            uuid="12345",
            user_id=1,
            value=False,
            type=OperationVariants.SetDeletedRecursive
        )

        transaction = TransactionsPost(operation)
        with patch.object(transaction, 'recursively_soft_delete') as mock_recursive_soft_delete:
            result = transaction.apply_operation()

        mock_recursive_operations.assert_called_once_with(model="test-table",
                                                          operation_type="set_deleted_recursive",
                                                          user_id=1,
                                                          conditions=[("deleted", True)])
        mock_recursive_ops.recursively_build_tree.assert_called_once_with(uuid="12345")
        self.assertFalse(mock_rmt.record_map.schema.deleted)
        mock_recursive_ops.update_from_record_map.assert_called_once_with(record_map=mock_rmt.record_map, commit=False,
                                                                          return_get=False)
        mock_recursive_soft_delete.assert_called_once_with(record_map_tree=mock_rmt, recursive_dal=mock_recursive_ops,
                                                           set_deleted=False)
        mock_recursive_ops.commit_or_rollback.assert_called_once()
        self.assertEqual({"mock_return": "mock"}, result)

    @patch('data_layer.transactions.transactions_post.RecursiveOperations')
    def test_hard_delete_operation(self, mock_recursive_operations):
        # Set up mocks for RecursiveOperations instances
        mock_recursive_ops1 = Mock()
        mock_recursive_ops2 = Mock()

        # Set up side_effect to return different mocks for each instantiation
        mock_recursive_operations.side_effect = [mock_recursive_ops1, mock_recursive_ops2]

        # Set up mock RecordMapTree for each RecursiveOperations instance
        mock_rmt1 = Mock()
        mock_rmt1.record_map.schema.uuid = 'uuid1'
        mock_rmt1.record_map.schema.user_id = 1

        mock_rmt2 = Mock()
        mock_rmt2.record_map.schema.uuid = 'uuid2'
        mock_rmt2.record_map.schema.user_id = 2

        # Mock the recursively_build_tree method to return the corresponding mock_rmt
        mock_recursive_ops1.recursively_build_tree.return_value = mock_rmt1
        mock_recursive_ops2.recursively_build_tree.return_value = mock_rmt2

        # Set up the deletion_targets as a list of tuples (uuid, user_id)
        deletion_targets = [('uuid1', 1), ('uuid2', 2)]

        # Create HardDeleteOperation instance
        operation = HardDeleteOperation(
            table='test-table',
            deletion_targets=deletion_targets,
            type=OperationVariants.HardDelete
        )

        # Create the TransactionsPost instance
        transaction = TransactionsPost(operation)

        # Mock recursively_hard_delete method on the transaction
        with patch.object(transaction, 'recursively_hard_delete') as mock_recursively_hard_delete:
            # Call apply_operation
            result = transaction.apply_operation()

        # Verify that RecursiveOperations was called with correct arguments for each target
        expected_calls = [
            call(model='test-table', operation_type='hard_delete', user_id=1),
            call(model='test-table', operation_type='hard_delete', user_id=2)
        ]
        self.assertEqual(mock_recursive_operations.call_args_list, expected_calls)

        # Verify that recursively_build_tree was called with correct uuids
        mock_recursive_ops1.recursively_build_tree.assert_called_once_with(uuid='uuid1')
        mock_recursive_ops2.recursively_build_tree.assert_called_once_with(uuid='uuid2')

        # Verify that delete was called with correct arguments
        mock_recursive_ops1.delete.assert_called_once_with(
            uuid='uuid1',
            user_id=1,
            commit=False
        )
        mock_recursive_ops2.delete.assert_called_once_with(
            uuid='uuid2',
            user_id=2,
            commit=False
        )

        # Verify that recursively_hard_delete was called with correct arguments
        expected_recursive_delete_calls = [
            call(record_map_tree=mock_rmt1, recursive_dal=mock_recursive_ops1),
            call(record_map_tree=mock_rmt2, recursive_dal=mock_recursive_ops2)
        ]
        self.assertEqual(mock_recursively_hard_delete.call_args_list, expected_recursive_delete_calls)

        # Verify that commit_or_rollback was called on each RecursiveOperations instance
        mock_recursive_ops1.commit_or_rollback.assert_called_once()
        mock_recursive_ops2.commit_or_rollback.assert_called_once()

        # Verify that result is True
        self.assertTrue(result)


if __name__ == '__main__':
    unittest.main()


