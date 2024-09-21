import unittest
from dataclasses import is_dataclass
from data_layer.transactions.operations import (
    OperationVariants,
    BaseOperation,
    SetOperation,
    ListInsertOperation,
    ListRemoveOperation,
    Operation
)
from server.tests.unittests.base_test import BaseTestCase


class TestOperationVariants(BaseTestCase):

    def test_operation_variants_enum(self):
        self.assertEqual(OperationVariants.Set.value, "set")
        self.assertEqual(OperationVariants.List_Insert.value, "listInsert")
        self.assertEqual(OperationVariants.List_Remove.value, "listRemove")

    def test_base_operation(self):
        operation = BaseOperation(
            table="test_table",
            uuid="12345",
            key=["field1"],
            value="test_value"
        )
        self.assertTrue(is_dataclass(operation))
        self.assertEqual(operation.table, "test_table")
        self.assertEqual(operation.uuid, "12345")
        self.assertEqual(operation.key, ["field1"])
        self.assertEqual(operation.value, "test_value")

    def test_set_operation(self):
        operation = SetOperation(
            table="test_table",
            uuid="12345",
            key=["field1"],
            value="test_value"
        )
        self.assertTrue(is_dataclass(operation))
        self.assertEqual(operation.type, OperationVariants.Set)
        self.assertEqual(operation.table, "test_table")
        self.assertEqual(operation.uuid, "12345")
        self.assertEqual(operation.key, ["field1"])
        self.assertEqual(operation.value, "test_value")

    def test_list_insert_operation_prepend(self):
        operation = ListInsertOperation(
            table="test_table",
            uuid="12345",
            key=["field1"],
            value="test_value",
            where="prepend"
        )
        self.assertTrue(is_dataclass(operation))
        self.assertEqual(operation.type, OperationVariants.List_Insert)
        self.assertEqual(operation.table, "test_table")
        self.assertEqual(operation.uuid, "12345")
        self.assertEqual(operation.key, ["field1"])
        self.assertEqual(operation.value, "test_value")
        self.assertEqual(operation.where, "prepend")

    def test_list_insert_operation_append(self):
        operation = ListInsertOperation(
            table="test_table",
            uuid="12345",
            key=["field1"],
            value="test_value",
            where="append"
        )
        self.assertTrue(is_dataclass(operation))
        self.assertEqual(operation.type, OperationVariants.List_Insert)
        self.assertEqual(operation.where, "append")

    def test_list_insert_operation_custom_dict(self):
        custom_where = {"index": 2}
        operation = ListInsertOperation(
            table="test_table",
            uuid="12345",
            key=["field1"],
            value="test_value",
            where=custom_where
        )
        self.assertTrue(is_dataclass(operation))
        self.assertEqual(operation.type, OperationVariants.List_Insert)
        self.assertEqual(operation.where, custom_where)

    def test_list_remove_operation(self):
        operation = ListRemoveOperation(
            table="test_table",
            uuid="12345",
            key=["field1"],
            value="test_value"
        )
        self.assertTrue(is_dataclass(operation))
        self.assertEqual(operation.type, OperationVariants.List_Remove)
        self.assertEqual(operation.table, "test_table")
        self.assertEqual(operation.uuid, "12345")
        self.assertEqual(operation.key, ["field1"])
        self.assertEqual(operation.value, "test_value")

    def test_operation_union_set(self):
        operation: Operation = SetOperation(
            table="test_table",
            uuid="12345",
            key=["field1"],
            value="test_value"
        )
        self.assertTrue(isinstance(operation, SetOperation))
        self.assertEqual(operation.type, OperationVariants.Set)

    def test_operation_union_list_insert(self):
        operation: Operation = ListInsertOperation(
            table="test_table",
            uuid="12345",
            key=["field1"],
            value="test_value",
            where="prepend"
        )
        self.assertTrue(isinstance(operation, ListInsertOperation))
        self.assertEqual(operation.type, OperationVariants.List_Insert)

    def test_operation_union_list_remove(self):
        operation: Operation = ListRemoveOperation(
            table="test_table",
            uuid="12345",
            key=["field1"],
            value="test_value"
        )
        self.assertTrue(isinstance(operation, ListRemoveOperation))
        self.assertEqual(operation.type, OperationVariants.List_Remove)


if __name__ == '__main__':
    unittest.main()
