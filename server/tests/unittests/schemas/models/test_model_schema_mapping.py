from server.tests.unittests.base_test import BaseTestCase
import unittest
from pydantic import ValidationError
from schemas.models.models import BlockSchema, CardSchema, PageSchema, SiteSchema
from schemas.models.model_schema_mapping import ModelSchemaMapping


class TestModelSchemaMapping(BaseTestCase):

    def test_instantiate_enum_valid(self):
        self.assertEqual(ModelSchemaMapping.instantiate_enum("BLOCK"), ModelSchemaMapping.BlockSchemaMap)
        self.assertEqual(ModelSchemaMapping.instantiate_enum("CARD"), ModelSchemaMapping.CardSchemaMap)
        self.assertEqual(ModelSchemaMapping.instantiate_enum("PAGE"), ModelSchemaMapping.PageSchemaMap)
        self.assertEqual(ModelSchemaMapping.instantiate_enum("SITE"), ModelSchemaMapping.SiteSchemaMap)

    def test_instantiate_enum_case_insensitive(self):
        self.assertEqual(ModelSchemaMapping.instantiate_enum("block"), ModelSchemaMapping.BlockSchemaMap)
        self.assertEqual(ModelSchemaMapping.instantiate_enum("Card"), ModelSchemaMapping.CardSchemaMap)

    def test_instantiate_enum_invalid(self):
        with self.assertRaises(ValueError):
            ModelSchemaMapping.instantiate_enum("INVALID")

    def test_validate_block_schema_full(self):
        block_data = {
            "uuid": "123",
            "parent": "456",
            "properties": {
                "type": "paragraph",
                "properties": {
                    "rich_text": {
                        "rich_text_type": "text",
                        "text": {"content": "Hello"},
                        "annotations": {"bold": False, "italics": False, "underline": False, "text_size": 12}
                    }
                }
            },
            "children": []
        }
        validated = ModelSchemaMapping.BlockSchemaMap.validate(block_data)
        self.assertIsInstance(validated, dict)
        self.assertEqual(validated["uuid"], "123")
        self.assertIn("deleted", validated)

    def test_validate_block_schema_flexible(self):
        block_data = {
            "uuid": "123",
            "parent": "456"
        }
        validated = ModelSchemaMapping.BlockSchemaMap.validate(block_data, flexible=True)
        self.assertIsInstance(validated, dict)
        self.assertEqual(validated["uuid"], "123")
        self.assertEqual(validated["parent"], "456")
        self.assertNotIn("properties", validated)
        self.assertNotIn("children", validated)
        self.assertNotIn("deleted", validated)

    def test_validate_card_schema_full(self):
        card_data = {
            "id": 1,
            "uuid": "123",
            "parent": "456",
            "children": [],
            "properties": {
                "rich_text": {
                    "rich_text_type": "text",
                    "text": {"content": "Card Title"},
                    "annotations": {"bold": False, "italics": False, "underline": False, "text_size": 12}
                }
            },
            "width": 100,
            "height": 100,
            "x_position": 0,
            "y_position": 0,
            "sub_url": "card-url"
        }
        validated = ModelSchemaMapping.CardSchemaMap.validate(card_data)
        self.assertIsInstance(validated, dict)
        self.assertEqual(validated["uuid"], "123")
        self.assertIn("deleted", validated)

    def test_validate_card_schema_flexible(self):
        card_data = {
            "id": 1,
            "uuid": "123",
            "width": 100,
            "height": 100
        }
        validated = ModelSchemaMapping.CardSchemaMap.validate(card_data, flexible=True)
        self.assertIsInstance(validated, dict)
        self.assertEqual(validated["uuid"], "123")
        self.assertEqual(validated["width"], 100)
        self.assertEqual(validated["height"], 100)
        self.assertNotIn("parent", validated)
        self.assertNotIn("children", validated)
        self.assertNotIn("properties", validated)
        self.assertNotIn("x_position", validated)
        self.assertNotIn("y_position", validated)
        self.assertNotIn("sub_url", validated)
        self.assertNotIn("deleted", validated)

    def test_validate_page_schema_full(self):
        page_data = {
            "id": 1,
            "uuid": "123",
            "parent": "456",
            "children": [],
            "properties": {
                "rich_text": {
                    "rich_text_type": "text",
                    "text": {"content": "Page Title"},
                    "annotations": {"bold": False, "italics": False, "underline": False, "text_size": 12}
                }
            },
            "sub_url": "page-url"
        }
        validated = ModelSchemaMapping.PageSchemaMap.validate(page_data)
        self.assertIsInstance(validated, dict)
        self.assertEqual(validated["uuid"], "123")
        self.assertIn("deleted", validated)

    def test_validate_page_schema_flexible(self):
        page_data = {
            "id": 1,
            "uuid": "123"
        }
        validated = ModelSchemaMapping.PageSchemaMap.validate(page_data, flexible=True)
        self.assertIsInstance(validated, dict)
        self.assertEqual(validated["id"], 1)
        self.assertEqual(validated["uuid"], "123")
        self.assertNotIn("parent", validated)
        self.assertNotIn("children", validated)
        self.assertNotIn("properties", validated)
        self.assertNotIn("sub_url", validated)
        self.assertNotIn("deleted", validated)

    def test_validate_site_schema_full(self):
        site_data = {
            "id": 1,
            "uuid": "123",
            "user_id": "user123",
            "children": [],
            "private_url": "private-url",
            "public_url": "public-url"
        }
        validated = ModelSchemaMapping.SiteSchemaMap.validate(site_data)
        self.assertIsInstance(validated, dict)
        self.assertEqual(validated["uuid"], "123")
        self.assertIn("deleted", validated)

    def test_validate_site_schema_flexible(self):
        site_data = {
            "id": 1,
            "uuid": "123",
            "user_id": "user123"
        }
        validated = ModelSchemaMapping.SiteSchemaMap.validate(site_data, flexible=True)
        self.assertIsInstance(validated, dict)
        self.assertEqual(validated["id"], 1)
        self.assertEqual(validated["uuid"], "123")
        self.assertEqual(validated["user_id"], "user123")
        self.assertNotIn("children", validated)
        self.assertNotIn("private_url", validated)
        self.assertNotIn("public_url", validated)
        self.assertNotIn("deleted", validated)

    def test_validate_missing_required_field_strict(self):
        card_data = {
            "id": 1,
            "parent": "456",
            "children": [],
            "properties": {
                "rich_text": {
                    "rich_text_type": "text",
                    "text": {"content": "Card Title"},
                    "annotations": {"bold": False, "italics": False, "underline": False, "text_size": 12}
                }
            },
            "width": 100,
            "height": 100,
            "x_position": 0,
            "y_position": 0,
            "sub_url": "card-url"
        }
        with self.assertRaises(ValueError):
            ModelSchemaMapping.CardSchemaMap.validate(card_data)

    def test_validate_missing_required_field_flexible(self):
        card_data = {
            "id": 1,
            "parent": "456"
        }
        validated = ModelSchemaMapping.CardSchemaMap.validate(card_data, flexible=True)
        self.assertIsInstance(validated, dict)
        self.assertEqual(validated["id"], 1)
        self.assertEqual(validated["parent"], "456")
        self.assertNotIn("uuid", validated)

    def test_validate_extra_field_strict(self):
        card_data = {
            "id": 1,
            "uuid": "123",
            "parent": "456",
            "children": [],
            "properties": {
                "rich_text": {
                    "rich_text_type": "text",
                    "text": {"content": "Card Title"},
                    "annotations": {"bold": False, "italics": False, "underline": False, "text_size": 12}
                }
            },
            "width": 100,
            "height": 100,
            "x_position": 0,
            "y_position": 0,
            "sub_url": "card-url",
            "extra_field": "should cause error"
        }
        with self.assertRaises(ValueError):
            ModelSchemaMapping.CardSchemaMap.validate(card_data)

    def test_validate_extra_field_flexible(self):
        card_data = {
            "id": 1,
            "uuid": "123",
            "extra_field": "should be ignored"
        }
        validated = ModelSchemaMapping.CardSchemaMap.validate(card_data, flexible=True)
        self.assertIsInstance(validated, dict)
        self.assertEqual(validated["id"], 1)
        self.assertEqual(validated["uuid"], "123")
        self.assertNotIn("extra_field", validated)


if __name__ == '__main__':
    unittest.main()
