import unittest
from data_layer.models.helper_functions.components.recursive_operations.recursive_operation_type import RecursiveOperationType


class TestRecursiveOperationType(unittest.TestCase):
    def test_instantiate_enum(self):
        """Test instantiate_enum with various inputs."""
        self.assertEqual(RecursiveOperationType.instantiate_enum("SET_deleted_Recursive"), RecursiveOperationType.SetDeletedRecursive)
        self.assertEqual(RecursiveOperationType.instantiate_enum("get_recursive"), RecursiveOperationType.GetRecursive)
        self.assertEqual(RecursiveOperationType.instantiate_enum("hard_delete"), RecursiveOperationType.HardDelete)

        with self.assertRaises(ValueError):
            RecursiveOperationType.instantiate_enum("invalid")

    def test_enum_values(self):
        """Test the enum values."""
        self.assertEqual(RecursiveOperationType.SetDeletedRecursive.value, "set_deleted_recursive")
        self.assertEqual(RecursiveOperationType.GetRecursive.value, "get_recursive")
        self.assertEqual(RecursiveOperationType.HardDelete.value, "hard_delete")


if __name__ == '__main__':
    unittest.main()