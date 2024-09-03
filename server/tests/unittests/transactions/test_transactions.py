import unittest
from unittest.mock import patch, Mock
from transactions.operations import (
    OperationVariants,
    BaseOperation,
    SetOperation,
    ListInsertOperation,
    ListRemoveOperation
)
from dataclasses import dataclass
from transactions.transactions import Transactions
from server.tests.unittests.base_test import BaseTestCase
from typing import List


class TestTransactions(BaseTestCase):

    def setUp(self):
        # Mock the ModelType and BaseDAL instantiations
        self.mock_model = Mock()
        self.mock_model_type = Mock(return_value=self.mock_model)
        self.mock_dal_session = Mock()
        self.mock_db = Mock()

        # Patch ModelType.instantiate_enum and dal.session
        self.model_type_patch = patch('transactions.transactions.ModelType.instantiate_enum', self.mock_model_type)
        self.dal_session_patch = patch('transactions.transactions.dal.session', return_value=self.mock_dal_session)
        self.base_dal_patch = patch('transactions.transactions.BaseDAL', return_value=self.mock_db)

        # Activate the patch for each test
        self.model_type_patch.start()
        self.dal_session_patch.start()
        self.base_dal_patch.start()

    def tearDown(self):
        patch.stopall()

    def test_traverse_nested_structures(self):
        # Set up the operation with a nested key path
        operation = SetOperation(
            table="test_table",
            uuid="12345",
            key=["level1", "level2", "level3"],
            value="new_value"
        )
        transaction = Transactions(operation=operation)

        # Case 1: Navigate existing structure
        current_data = {"level1": {"level2": {"level3": "existing_value"}}}
        result = transaction.traverse_nested_structures(current_data)
        self.assertEqual(result, {"level3": "existing_value"})
        self.assertEqual(current_data, {"level1": {"level2": {"level3": "existing_value"}}})

        # Case 2: Create missing nested structure
        current_data = {}
        result = transaction.traverse_nested_structures(current_data)
        self.assertEqual(result, {})
        self.assertEqual(current_data, {"level1": {"level2": {}}})

    @patch("transactions.transactions.RecordMap")
    def test_apply_set_operation_create_new_record(self, patch_record_map):
        record_map = Mock()
        patch_record_map.return_value = record_map

        operation = SetOperation(
            table="test_table",
            uuid="12345",
            key=[],
            value={"field1": "value1"}
        )
        transaction = Transactions(operation=operation)

        mock_record_map = Mock()
        self.mock_db.create.return_value = mock_record_map

        # Run the method
        result = transaction.apply_operation()

        # Assertions
        self.mock_model_type.assert_called_once_with("test_table")
        self.mock_db.create.assert_called_once_with(record_map)
        self.assertEqual(result, mock_record_map)

    def test_apply_set_operation_update_existing_record(self):
        # Set up the operation
        operation = SetOperation(
            table="test_table",
            uuid="12345",
            key=["field1", "nested_key"],
            value="new_value"
        )
        transaction = Transactions(operation=operation)

        mock_record_map = Mock()
        self.mock_db.get.return_value = mock_record_map

        # Example with very simple data
        mock_record_map.data = {"field1": {"nested_key": "old_value"}}

        result = transaction.apply_operation()

        self.mock_model_type.assert_called_once_with("test_table")
        self.mock_db.get.assert_called_once_with(uuid="12345", desired_fields=["field1"])
        self.mock_db.update.assert_called_once_with(mock_record_map)
        self.assertEqual(result, mock_record_map)
        self.assertEqual(mock_record_map.data["field1"], {"nested_key": "new_value"})

        # Test TypeError if returns a list
        operation = SetOperation(
            table="test_table",
            uuid="12345",
            key=["field1", "nested_key", "old_value"],
            value="new_value"
        )
        transaction = Transactions(operation=operation)

        mock_record_map.data = {"field1": {"nested_key": ["old_value"]}}

        # Use assertRaises to test that TypeError is raised
        with self.assertRaises(TypeError) as context:
            transaction.apply_operation()

    def test_apply_list_insert_operation_prepend(self):
        # Set up the operation
        operation = ListInsertOperation(
            table="test_table",
            uuid="12345",
            key=["field1"],
            value="new_value",
            where="prepend"
        )
        transaction = Transactions(operation=operation)

        mock_record_map = Mock()
        self.mock_db.get.return_value = mock_record_map

        # Mock existing data
        mock_record_map.data = {"field1": ["old_value"]}

        # Run the method
        result = transaction.apply_operation()

        # Assertions
        self.mock_model_type.assert_called_once_with("test_table")
        self.mock_db.get.assert_called_once_with(uuid="12345", desired_fields=["field1"])
        self.mock_db.update.assert_called_once_with(mock_record_map)
        self.assertEqual(result, mock_record_map)
        self.assertEqual(mock_record_map.data["field1"], ["new_value", "old_value"])

    def test_apply_list_insert_operation_append(self):
        # Set up the operation
        operation = ListInsertOperation(
            table="test_table",
            uuid="12345",
            key=["field1"],
            value={"new_key": "new_value"},
            where="append"
        )
        transaction = Transactions(operation=operation)

        mock_record_map = Mock()
        self.mock_db.get.return_value = mock_record_map

        # Mock existing data
        mock_record_map.data = {"field1": ["old_value"]}

        # Run the method
        result = transaction.apply_operation()

        # Assertions
        self.mock_model_type.assert_called_once_with("test_table")
        self.mock_db.get.assert_called_once_with(uuid="12345", desired_fields=["field1"])
        self.mock_db.update.assert_called_once_with(mock_record_map)
        self.assertEqual(result, mock_record_map)
        self.assertEqual(mock_record_map.data["field1"], ["old_value", {"new_key": "new_value"}])

    def test_apply_list_remove_operation(self):
        # Set up the operation
        operation = ListRemoveOperation(
            table="test_table",
            uuid="12345",
            key=["field1"],
            value="old_value"
        )
        transaction = Transactions(operation=operation)

        mock_record_map = Mock()
        self.mock_db.get.return_value = mock_record_map

        # Mock existing data
        mock_record_map.data = {"field1": ["old_value", "another_value"]}

        # Run the method
        result = transaction.apply_operation()

        # Assertions
        self.mock_model_type.assert_called_once_with("test_table")
        self.mock_db.get.assert_called_once_with(uuid="12345")
        self.mock_db.update.assert_called_once_with(mock_record_map)
        self.assertEqual(result, mock_record_map)
        self.assertEqual(mock_record_map.data["field1"], ["another_value"])

    def test_apply_operation_invalid_operation(self):
        # Set up an invalid operation
        @dataclass
        class InvalidOperation(BaseOperation):
            pass

        operation = InvalidOperation(
            table="test_table",
            uuid="12345",
            key=["field1"],
            value="value",
        )
        transaction = Transactions(operation=operation)

        # Run the method and expect an error
        with self.assertRaises(ValueError) as context:
            transaction.apply_operation()


if __name__ == '__main__':
    unittest.main()
