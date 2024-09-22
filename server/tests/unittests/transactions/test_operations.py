import unittest
from pydantic import ValidationError
from data_layer.transactions.operations import (
    OperationVariants,
    BaseOperation,
    SetOperation,
    ListInsertOperation,
    ListRemoveOperation,
    Operation
)


class TestOperations(unittest.TestCase):

    def setUp(self):
        # Setup common valid data for operations
        self.common_data = {
            "table": "user_table",
            "uuid": "123e4567-e89b-12d3-a456-426614174000",
            "key": ["field1", "field2"],
            "value": "some_value"
        }

    def test_set_operation_success(self):
        # Test successful creation of a SetOperation
        set_op = SetOperation(**self.common_data)
        self.assertEqual(set_op.type, OperationVariants.Set)
        self.assertEqual(set_op.table, "user_table")

    def test_list_insert_operation_success(self):
        # Test successful creation of a ListInsertOperation with 'prepend'
        list_insert_op = ListInsertOperation(**self.common_data, where="prepend")
        self.assertEqual(list_insert_op.type, OperationVariants.List_Insert)
        self.assertEqual(list_insert_op.where, "prepend")

        # Test with 'append'
        list_insert_op_append = ListInsertOperation(**self.common_data, where="append")
        self.assertEqual(list_insert_op_append.where, "append")

    def test_list_insert_operation_with_dict(self):
        # Test successful creation of a ListInsertOperation with a dict as 'where'
        where_condition = {"index": 2}
        list_insert_op = ListInsertOperation(**self.common_data, where=where_condition)
        self.assertEqual(list_insert_op.where, where_condition)

    def test_list_remove_operation_success(self):
        # Test successful creation of a ListRemoveOperation
        list_remove_op = ListRemoveOperation(**self.common_data)
        self.assertEqual(list_remove_op.type, OperationVariants.List_Remove)

    def test_invalid_operation_type(self):
        # Test creating an operation with an invalid type should raise ValidationError
        invalid_data = {**self.common_data, "type": "invalidType"}
        with self.assertRaises(ValidationError):
            BaseOperation(**invalid_data)

    def test_extra_fields_forbidden(self):
        # Test that extra fields in the base operation are forbidden
        invalid_data = {**self.common_data, "extra_field": "not_allowed"}
        with self.assertRaises(ValidationError):
            SetOperation(**invalid_data)

    def test_union_operation_type(self):
        # Test that each operation can be instantiated as part of the Operation union
        set_op: Operation = SetOperation(**self.common_data)
        self.assertIsInstance(set_op, SetOperation)

        list_insert_op: Operation = ListInsertOperation(**self.common_data, where="append")
        self.assertIsInstance(list_insert_op, ListInsertOperation)

        list_remove_op: Operation = ListRemoveOperation(**self.common_data)
        self.assertIsInstance(list_remove_op, ListRemoveOperation)

    def test_invalid_where_for_list_insert(self):
        # Test invalid 'where' value in ListInsertOperation raises ValidationError
        with self.assertRaises(ValidationError):
            ListInsertOperation(**self.common_data, where="invalid")

    def test_missing_required_fields(self):
        # Test missing required fields should raise ValidationError
        invalid_data = {
            "uuid": "123e4567-e89b-12d3-a456-426614174000",
            "key": ["field1", "field2"]
            # Missing 'table' and 'value'
        }
        with self.assertRaises(ValidationError):
            SetOperation(**invalid_data)


if __name__ == '__main__':
    unittest.main()
