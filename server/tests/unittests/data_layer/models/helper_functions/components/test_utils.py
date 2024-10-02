import unittest
from typing import List, Tuple, Any
from data_layer.models.helper_functions.components.recursive_operation_type import RecursiveOperationType, \
    set_core_conditions


class TestRecursiveOperationType(unittest.TestCase):
    def test_instantiate_enum(self):
        """Test instantiate_enum with various inputs."""
        self.assertEqual(RecursiveOperationType.instantiate_enum("SET"), RecursiveOperationType.SetRecursive)
        self.assertEqual(RecursiveOperationType.instantiate_enum("get_recursive"), RecursiveOperationType.GetRecursive)
        self.assertEqual(RecursiveOperationType.instantiate_enum("SOFT_DELETE"), RecursiveOperationType.SoftDelete)
        self.assertEqual(RecursiveOperationType.instantiate_enum("hard_delete"), RecursiveOperationType.HardDelete)

        with self.assertRaises(ValueError):
            RecursiveOperationType.instantiate_enum("invalid")

    def test_enum_values(self):
        """Test the enum values."""
        self.assertEqual(RecursiveOperationType.SetRecursive.value, "set")
        self.assertEqual(RecursiveOperationType.GetRecursive.value, "get_recursive")
        self.assertEqual(RecursiveOperationType.SoftDelete.value, "soft_delete")
        self.assertEqual(RecursiveOperationType.HardDelete.value, "hard_delete")


class TestSetCoreConditions(unittest.TestCase):
    def test_set_core_conditions_without_check_deleted(self):
        """Test set_core_conditions with check_deleted=False."""
        user_id = 1
        uuid = "test-uuid"
        check_deleted = False

        result = set_core_conditions(user_id, uuid, check_deleted)

        expected = [("uuid", "test-uuid"), ("user_id", 1), ("deleted", False)]
        self.assertListEqual(result, expected)


if __name__ == '__main__':
    unittest.main()