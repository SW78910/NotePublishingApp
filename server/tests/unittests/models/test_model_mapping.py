import unittest
from server.tests.unittests.base_test import BaseTestCase
from models.model_definition.model_mapping import ModelType


class TestModelType(BaseTestCase):
    def test_instantiate_enum_block(self):
        """Test instantiate_enum with 'BLOCK' input."""
        result = ModelType.instantiate_enum("BLOCK")
        self.assertEqual(result, ModelType.BLOCK)

    def test_instantiate_enum_card(self):
        """Test instantiate_enum with 'CARD' input."""
        result = ModelType.instantiate_enum("CARD")
        self.assertEqual(result, ModelType.CARD)

    def test_instantiate_enum_page(self):
        """Test instantiate_enum with 'PAGE' input."""
        result = ModelType.instantiate_enum("PAGE")
        self.assertEqual(result, ModelType.PAGE)

    def test_instantiate_enum_site(self):
        """Test instantiate_enum with 'SITE' input."""
        result = ModelType.instantiate_enum("SITE")
        self.assertEqual(result, ModelType.SITE)

    def test_instantiate_enum_case_insensitive(self):
        """Test instantiate_enum is case insensitive."""
        self.assertEqual(ModelType.instantiate_enum("block"), ModelType.BLOCK)
        self.assertEqual(ModelType.instantiate_enum("Card"), ModelType.CARD)
        self.assertEqual(ModelType.instantiate_enum("page"), ModelType.PAGE)
        self.assertEqual(ModelType.instantiate_enum("siTE"), ModelType.SITE)

    def test_instantiate_enum_invalid_input(self):
        """Test instantiate_enum with invalid input raises an error."""
        with self.assertRaises(ValueError):
            ModelType.instantiate_enum("invalid")
        with self.assertRaises(ValueError):
            ModelType.instantiate_enum("")
        with self.assertRaises(ValueError):
            ModelType.instantiate_enum("123")


if __name__ == '__main__':
    unittest.main()