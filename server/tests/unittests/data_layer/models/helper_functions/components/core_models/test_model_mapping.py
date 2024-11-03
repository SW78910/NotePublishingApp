import unittest
from data_layer.models.helper_functions.components.core_models.model_mapping import ModelType


class TestModelType(unittest.TestCase):
    def test_instantiate_enum(self):
        """Test instantiate_enum with various inputs."""
        self.assertEqual(ModelType.instantiate_enum("BLOCK"), ModelType.BLOCK)
        self.assertEqual(ModelType.instantiate_enum("card"), ModelType.CARD)
        self.assertEqual(ModelType.instantiate_enum("Page"), ModelType.PAGE)
        self.assertEqual(ModelType.instantiate_enum("spaCE"), ModelType.SPACE)
        self.assertEqual(ModelType.instantiate_enum("siTE"), ModelType.SITE)

        with self.assertRaises(ValueError):
            ModelType.instantiate_enum("invalid")

    def test_get_child_model(self):
        """Test get_child_model for all ModelTypes."""
        self.assertEqual(ModelType.SITE.get_child_model(), ModelType.SPACE)
        self.assertEqual(ModelType.SPACE.get_child_model(), ModelType.PAGE)
        self.assertEqual(ModelType.PAGE.get_child_model(), ModelType.CARD)
        self.assertEqual(ModelType.CARD.get_child_model(), ModelType.BLOCK)
        self.assertEqual(ModelType.BLOCK.get_child_model(), ModelType.BLOCK)

    def test_to_str_plural(self):
        """Test to_str_plural for all ModelTypes."""
        self.assertEqual(ModelType.SITE.to_str_plural(), "sites")
        self.assertEqual(ModelType.SPACE.to_str_plural(), "spaces")
        self.assertEqual(ModelType.PAGE.to_str_plural(), "pages")
        self.assertEqual(ModelType.CARD.to_str_plural(), "cards")
        self.assertEqual(ModelType.BLOCK.to_str_plural(), "blocks")

    def test_to_str(self):
        """Test to_str for all ModelTypes."""
        self.assertEqual(ModelType.SITE.to_str(), "site")
        self.assertEqual(ModelType.SPACE.to_str(), "space")
        self.assertEqual(ModelType.PAGE.to_str(), "page")
        self.assertEqual(ModelType.CARD.to_str(), "card")
        self.assertEqual(ModelType.BLOCK.to_str(), "block")


if __name__ == '__main__':
    unittest.main()