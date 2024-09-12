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
        # Mock the necessary components
        self.mock_model = Mock()
        self.mock_dal_session = Mock()
        self.mock_db = Mock()

        # Patch dal.session and BaseDAL
        self.dal_session_patch = patch('transactions.transactions.dal.session', return_value=self.mock_dal_session)
        self.base_dal_patch = patch('transactions.transactions.BaseDAL', return_value=self.mock_db)

        # Start the patches
        self.dal_session_patch.start()
        self.base_dal_patch.start()

    def tearDown(self):
        patch.stopall()

    def test_traverse_nested_structures(self):
        # Set up operation with a nested key path
        operation = SetOperation(
            table="test_table",
            uuid="12345",
            key=["level1", "level2", "level3"],
            value="new_value"
        )
        transaction = Transactions(operation=operation)

        # Case 1: Traverse existing structure
        current_data = {"level1": {"level2": {"level3": "existing_value"}}}
        result = transaction.traverse_nested_structures(current_data)
        self.assertEqual(result, {"level3": "existing_value"})

        # Case 2: Create missing structure
        current_data = {}
        result = transaction.traverse_nested_structures(current_data)
        self.assertEqual(result, {})
        self.assertEqual(current_data, {"level1": {"level2": {}}})

    @patch("transactions.transactions.RecordMap")
    def test_apply_set_operation_create_new_record(self, mock_record_map_cls):
        # Mock RecordMap and SetOperation without a key (creating a new record)
        operation = SetOperation(
            table="test_table",
            uuid="12345",
            key=[],
            value={"field1": "value1"}
        )
        transaction = Transactions(operation=operation)

        mock_record_map = Mock()
        mock_record_map_cls.return_value = mock_record_map
        self.mock_db.create.return_value = mock_record_map

        # Run the method
        result = transaction.apply_operation()

        # Assertions
        self.mock_db.create.assert_called_once_with(mock_record_map)
        self.assertEqual(result, mock_record_map)

    def test_apply_set_operation_update_existing_record(self):
        # Mock SetOperation with an existing key path
        operation = SetOperation(
            table="test_table",
            uuid="12345",
            key=["field1", "nested_key"],
            value="new_value"
        )
        transaction = Transactions(operation=operation)

        mock_record_map = Mock()
        self.mock_db.get_by_uuid.return_value = mock_record_map

        # Mock existing data
        mock_record_map.data = {"field1": {"nested_key": "old_value"}}

        # Run the method
        result = transaction.apply_operation()

        # Assertions
        self.mock_db.get_by_uuid.assert_called_once_with(uuid="12345", conditions=[("deleted", False)], desired_fields=["field1"])
        self.mock_db.update_from_record_map.assert_called_once_with(mock_record_map)
        self.assertEqual(result, mock_record_map)
        self.assertEqual(mock_record_map.data["field1"], {"nested_key": "new_value"})

    def test_apply_list_insert_operation_prepend(self):
        # Mock ListInsertOperation for prepend
        operation = ListInsertOperation(
            table="test_table",
            uuid="12345",
            key=["field1"],
            value="new_value",
            where="prepend"
        )
        transaction = Transactions(operation=operation)

        mock_record_map = Mock()
        self.mock_db.get_by_uuid.return_value = mock_record_map

        # Mock existing list
        mock_record_map.data = {"field1": ["old_value"]}

        # Run the method
        result = transaction.apply_operation()

        # Assertions
        self.mock_db.get_by_uuid.assert_called_once_with(uuid="12345", conditions=[("deleted", False)], desired_fields=["field1"])
        self.mock_db.update_from_record_map.assert_called_once_with(mock_record_map)
        self.assertEqual(result, mock_record_map)
        self.assertEqual(mock_record_map.data["field1"], ["new_value", "old_value"])

    def test_apply_list_insert_operation_append(self):
        # Mock ListInsertOperation for append
        operation = ListInsertOperation(
            table="test_table",
            uuid="12345",
            key=["field1"],
            value={"new_key": "new_value"},
            where="append"
        )
        transaction = Transactions(operation=operation)

        mock_record_map = Mock()
        self.mock_db.get_by_uuid.return_value = mock_record_map

        # Mock existing list
        mock_record_map.data = {"field1": ["old_value"]}

        # Run the method
        result = transaction.apply_operation()

        # Assertions
        self.mock_db.get_by_uuid.assert_called_once_with(uuid="12345", conditions=[("deleted", False)], desired_fields=["field1"])
        self.mock_db.update_from_record_map.assert_called_once_with(mock_record_map)
        self.assertEqual(result, mock_record_map)
        self.assertEqual(mock_record_map.data["field1"], ["old_value", {"new_key": "new_value"}])

    def test_apply_list_remove_operation(self):
        # Mock ListRemoveOperation
        operation = ListRemoveOperation(
            table="test_table",
            uuid="12345",
            key=["field1"],
            value="old_value"
        )
        transaction = Transactions(operation=operation)

        mock_record_map = Mock()
        self.mock_db.get_by_uuid.return_value = mock_record_map

        # Mock existing list
        mock_record_map.data = {"field1": ["old_value", "another_value"]}

        # Run the method
        result = transaction.apply_operation()

        # Assertions
        self.mock_db.get_by_uuid.assert_called_once_with(uuid="12345", conditions=[("deleted", False)], desired_fields=["field1"])
        self.mock_db.update_from_record_map.assert_called_once_with(mock_record_map)
        self.assertEqual(result, mock_record_map)
        self.assertEqual(mock_record_map.data["field1"], ["another_value"])

    def test_apply_operation_invalid_operation(self):
        # Mock an invalid operation type
        class InvalidOperation:
            table = "test_table"
            uuid = "12345"
            key = ["field1"]
            value = "value"

        operation = InvalidOperation()
        transaction = Transactions(operation=operation)

        # Assert that an error is raised
        with self.assertRaises(ValueError):
            transaction.apply_operation()


if __name__ == '__main__':
    unittest.main()