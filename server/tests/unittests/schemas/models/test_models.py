import unittest
from pydantic import ValidationError
from data_layer.schemas.models.models import BlockSchema, CardSchema, PageSchema, SiteSchema, UserSchema, BaseModelSchema
from server.tests.unittests.base_test import BaseTestCase
from typing import List, Optional


class TestBaseModelSchema(BaseTestCase):
    def setUp(self):
        # Example model data
        self.model_data_complete = {
            "uuid": "uuid-123",
            "parent": "parent-uuid-123",
            "children": ["child-uuid-123"],
            "deleted": False
        }

        self.model_data_partial = {
            "uuid": "uuid-123",
            "deleted": True
        }

    def test_create_partial_schema_valid(self):
        class ExampleSchema(BaseModelSchema):
            uuid: str
            parent: str
            children: List[str]
            deleted: Optional[bool] = False

        # Creating partial schema
        partial_schema_class = ExampleSchema.create_partial_schema(self.model_data_partial)
        partial_instance = partial_schema_class(**self.model_data_partial)

        self.assertEqual(partial_instance.uuid, "uuid-123")
        self.assertEqual(partial_instance.deleted, True)


class TestBlockSchema(BaseTestCase):
    def setUp(self):
        # Valid properties for block schema
        self.valid_block_properties = {
            "type": "paragraph",
            "properties": {
                "rich_text": {
                    "rich_text_type": "text",
                    "text": {
                        "content": "Sample paragraph content",
                        "link": "https://example.com"
                    },
                    "annotations": {
                        "bold": True,
                        "italics": False,
                        "underline": True,
                        "text_size": 12
                    }
                }
            }
        }

        self.invalid_block_properties = {
            "type": "paragraph",
            "properties": {
                "rich_text": {
                    "rich_text_type": "text",
                    "text": {
                        "content": "Sample paragraph content"
                    },
                    "annotations": {
                        "bold": True,
                        "italics": False,
                        "underline": True,
                        "text_size": -1  # Invalid text size
                    }
                }
            }
        }

    def test_valid_block_schema(self):
        block_schema = BlockSchema(
            uuid="block-uuid-123",
            properties=self.valid_block_properties,
            children=["child-uuid-123"],
            deleted=False
        )
        self.assertEqual(block_schema.uuid, "block-uuid-123")

    def test_invalid_block_schema_missing_properties(self):
        with self.assertRaises(ValueError):
            BlockSchema(
                uuid="block-uuid-123",
                parent="parent-uuid-123",
                properties={},  # Missing 'type' and 'properties'
                children=["child-uuid-123"],
                deleted=False
            )

    def test_invalid_block_schema_invalid_properties(self):
        with self.assertRaises(ValueError):
            BlockSchema(
                uuid="block-uuid-123",
                parent="parent-uuid-123",
                properties=self.invalid_block_properties,  # Invalid text size
                children=["child-uuid-123"],
                deleted=False
            )


class TestCardSchema(BaseTestCase):
    def setUp(self):
        # Valid properties for card schema
        self.valid_card_properties = {
            "rich_text": {
                "rich_text_type": "text",
                "text": {
                    "content": "Title content",
                    "link": "https://example.com"
                },
                "annotations": {
                    "bold": True,
                    "italics": False,
                    "underline": True,
                    "text_size": 32
                }
            }
        }

        self.invalid_card_properties = {
            "rich_text": {
                "rich_text_type": "text",
                "text": {
                    "content": "Title content"
                },
                "annotations": {
                    "bold": True,
                    "italics": False,
                    "underline": True,
                    "text_size": -5  # Invalid text size
                }
            }
        }

    def test_valid_card_schema(self):
        card_schema = CardSchema(
            id=1,
            uuid="card-uuid-123",
            children=["child-uuid-123"],
            properties=self.valid_card_properties,
            width=200,
            height=100,
            x_position=50,
            y_position=50,
            sub_url="/title",
            deleted=False
        )
        self.assertEqual(card_schema.uuid, "card-uuid-123")

    def test_invalid_card_schema_invalid_properties(self):
        with self.assertRaises(ValueError):
            CardSchema(
                id=1,
                uuid="card-uuid-123",
                parent="parent-uuid-123",
                children=["child-uuid-123"],
                properties=self.invalid_card_properties,  # Invalid properties
                width=200,
                height=100,
                x_position=50,
                y_position=50,
                sub_url="/title",
                deleted=False
            )


class TestPageSchema(BaseTestCase):
    def setUp(self):
        # Valid properties for page schema
        self.valid_page_properties = {
            "rich_text": {
                "rich_text_type": "text",
                "text": {
                    "content": "Page content",
                    "link": "https://example.com"
                },
                "annotations": {
                    "bold": True,
                    "italics": False,
                    "underline": True,
                    "text_size": 32
                }
            }
        }

        self.invalid_page_properties = {
            "rich_text": {
                "rich_text_type": "text",
                "text": {
                    "content": "Page content"
                },
                "annotations": {
                    "bold": True,
                    "italics": False,
                    "underline": True,
                    "text_size": -5  # Invalid text size
                }
            }
        }

    def test_valid_page_schema(self):
        page_schema = PageSchema(
            id=1,
            uuid="page-uuid-123",
            children=["child-uuid-123"],
            properties=self.valid_page_properties,
            sub_url="/page",
            deleted=False
        )
        self.assertEqual(page_schema.uuid, "page-uuid-123")

    def test_invalid_page_schema_invalid_properties(self):
        with self.assertRaises(ValueError):
            PageSchema(
                id=1,
                uuid="page-uuid-123",
                parent="parent-uuid-123",
                children=["child-uuid-123"],
                properties=self.invalid_page_properties,  # Invalid properties
                sub_url="/page",
                deleted=False
            )


class TestSiteSchema(BaseTestCase):
    def test_valid_site_schema(self):
        site_schema = SiteSchema(
            id=1,
            uuid="site-uuid-123",
            user_id=1,
            children=["child-uuid-123"],
            private_url="https://private.example.com",
            public_url="https://public.example.com",
            deleted=False
        )
        self.assertEqual(site_schema.uuid, "site-uuid-123")

    def test_invalid_site_schema_missing_required_fields(self):
        with self.assertRaises(ValidationError):
            SiteSchema(
                id=1,
                uuid="site-uuid-123",
                user_id="user-uuid-123",
                children=[],  # Missing required children
                private_url=None,  # Missing private URL
                public_url="https://public.example.com",
                deleted=False
            )

    class TestUsersSchema(BaseTestCase):
        def setUp(self):
            self.valid_user_data = {
                "id": 1,
                "uuid": "user-uuid-123",
                "email": "user@example.com",
                "password": "securepassword",
                "confirmed": True,
                "deleted": False
            }

        def test_valid_users_schema(self):
            user_schema = UserSchema(**self.valid_user_data)
            self.assertEqual(user_schema.uuid, "user-uuid-123")
            self.assertEqual(user_schema.email, "user@example.com")
            self.assertTrue(user_schema.confirmed)
            self.assertFalse(user_schema.deleted)

        def test_invalid_users_schema_missing_required_fields(self):
            invalid_data = self.valid_user_data.copy()
            del invalid_data["email"]
            with self.assertRaises(ValidationError):
                UserSchema(**invalid_data)


if __name__ == '__main__':
    unittest.main()
