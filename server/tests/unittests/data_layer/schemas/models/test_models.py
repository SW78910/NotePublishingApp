import unittest
from pydantic import ValidationError
from data_layer.schemas.components.models.models import (
    CreateBlockSchema,
    UpdateBlockSchema,
    GetBlockSchema,
    CreateCardSchema,
    UpdateCardSchema,
    GetCardSchema,
    CreatePageSchema,
    UpdatePageSchema,
    GetPageSchema,
    CreateSpaceSchema,
    UpdateSpaceSchema,
    GetSpaceSchema,
    CreateSiteSchema,
    UpdateSiteSchema,
    GetSiteSchema,
    BaseModelSchema
)
from data_layer.schemas.components.properties.site_properties import SiteProperties
from data_layer.schemas.components.properties.space_page_card import TitleProperty
from data_layer.schemas.components.properties.block import BlockProperties, ParagraphBlockProperties, BlockTypeEnum
from data_layer.schemas.components.properties.rich_text import RichTextObject


class TestBlockSchemas(unittest.TestCase):
    def setUp(self):
        self.valid_rich_text = RichTextObject(
            rich_text_type="text",
            text={"content": "Sample content"},
            annotations={"bold": True, "italics": False, "underline": True, "text_size": 12}
        )
        self.paragraph_block = ParagraphBlockProperties(rich_text=self.valid_rich_text)
        block_data = {
            "type": BlockTypeEnum.paragraph.value,
            "properties": self.paragraph_block.model_dump()
        }
        self.block = BlockProperties.model_validate(block_data)

    def test_create_block_schema_valid(self):
        valid_data = {
            'uuid': 'block-uuid',
            'user_id': 1,
            'properties': self.block,  # Assuming minimal valid properties
            'children': ['child-uuid-1', 'child-uuid-2'],
            'deleted': False
        }
        create_block = CreateBlockSchema(**valid_data)
        self.assertEqual(create_block.uuid, 'block-uuid')

    def test_create_block_schema_invalid_missing_fields(self):
        invalid_data = {
            'uuid': 'block-uuid',
            # 'user_id' is missing
            'properties': self.block,
            'children': ['child-uuid-1', 'child-uuid-2'],
        }
        with self.assertRaises(ValidationError):
            CreateBlockSchema(**invalid_data)

    def test_create_block_schema_invalid_extra_fields(self):
        invalid_data = {
            'uuid': 'block-uuid',
            'user_id': 1,
            'properties': self.block,  # Assuming minimal valid properties
            'children': ['child-uuid-1', 'child-uuid-2'],
            'deleted': False,
            "extra_fields": "extra"
        }
        with self.assertRaises(ValidationError):
            CreateBlockSchema(**invalid_data)

    def test_update_block_schema_valid(self):
        valid_data = {
            'uuid': 'block-uuid',
            'user_id': 1,
            'properties': self.block,
            'children': ['child-uuid-1'],
            'deleted': True
        }
        update_block = UpdateBlockSchema(**valid_data)
        self.assertEqual(update_block.deleted, True)

    def test_update_block_schema_invalid_no_fields(self):
        invalid_data = {
            'uuid': 'block-uuid',
            'user_id': 1
            # All optional fields are None
        }
        with self.assertRaises(ValidationError):
            UpdateBlockSchema(**invalid_data)

    def test_get_block_schema_valid(self):
        valid_data = {
            'uuid': 'block-uuid',
            'user_id': 1,
            'properties': self.block,
            'children': ['child-uuid-1'],
            'deleted': False
        }
        get_block = GetBlockSchema(**valid_data)
        self.assertEqual(get_block.deleted, False)

    def test_get_block_schema_invalid_extra_fields(self):
        invalid_data = {
            'uuid': 'block-uuid',
            'user_id': 1,
            'properties': self.block,
            'children': ['child-uuid-1'],
            'deleted': False,
            'extra_field': 'extra'
        }
        with self.assertRaises(ValidationError):
            GetBlockSchema(**invalid_data)


class TestCardSchemas(unittest.TestCase):
    def setUp(self):
        self.valid_rich_text = RichTextObject(
            rich_text_type="text",
            text={"content": "Sample content"},
            annotations={"bold": True, "italics": False, "underline": True, "text_size": 12}
        )
        self.paragraph_block = ParagraphBlockProperties(rich_text=self.valid_rich_text)

    def test_create_card_schema_valid(self):
        valid_data = {
            'uuid': 'card-uuid',
            'user_id': 1,
            'children': ['child-uuid-1'],
            'properties': TitleProperty(rich_text=self.valid_rich_text),
            'width': 100,
            'height': 200,
            'x_position': 10,
            'y_position': 20,
            'sub_url': '/sample-url',
            'deleted': False
        }
        create_card = CreateCardSchema(**valid_data)
        self.assertEqual(create_card.width, 100)

    def test_create_card_schema_invalid_missing_properties(self):
        invalid_data = {
            'uuid': 'card-uuid',
            'user_id': 1,
            'children': ['child-uuid-1'],
            # 'properties' is missing
            'width': 100,
            'height': 200,
            'x_position': 10,
            'y_position': 20,
            'sub_url': '/sample-url',
        }
        with self.assertRaises(ValidationError):
            CreateCardSchema(**invalid_data)

    def test_create_card_schema_invalid_extra_fields(self):
        invalid_data = {
            'uuid': 'card-uuid',
            'user_id': 1,
            'children': ['child-uuid-1'],
            'properties': TitleProperty(rich_text=self.valid_rich_text),
            'width': 100,
            'height': 200,
            'x_position': 10,
            'y_position': 20,
            'sub_url': '/sample-url',
            'deleted': False,
            'extra_fields': 'extra'
        }
        with self.assertRaises(ValidationError):
            CreateCardSchema(**invalid_data)

    def test_update_card_schema_valid(self):
        valid_data = {
            'uuid': 'card-uuid',
            'user_id': 1,
            'width': 150,
            'height': 250
        }
        update_card = UpdateCardSchema(**valid_data)
        self.assertEqual(update_card.width, 150)

    def test_update_card_schema_invalid_no_fields(self):
        invalid_data = {
            'uuid': 'card-uuid',
            'user_id': 1
            # All optional fields are None
        }
        with self.assertRaises(ValidationError):
            UpdateCardSchema(**invalid_data)

    def test_update_card_schema_invalid_extra_fields(self):
        invalid_data = {
            'uuid': 'card-uuid',
            'user_id': 1,
            'width': 150,
            'height': 250,
            'extra_field': 'extra'
        }
        with self.assertRaises(ValidationError):
            UpdateCardSchema(**invalid_data)

    def test_get_card_schema_valid(self):
        valid_data = {
            'uuid': 'card-uuid',
            'user_id': 1,
            'children': ['child-uuid-1'],
            'properties': TitleProperty(rich_text=self.valid_rich_text),
            'width': 100,
            'height': 200,
            'x_position': 10,
            'y_position': 20,
            'sub_url': '/sample-url',
            'deleted': False
        }
        get_card = GetCardSchema(**valid_data)
        self.assertEqual(get_card.sub_url, '/sample-url')

    def test_get_card_schema_invalid_extra_fields(self):
        invalid_data = {
            'uuid': 'card-uuid',
            'user_id': 1,
            'children': ['child-uuid-1'],
            'properties': TitleProperty(rich_text=self.valid_rich_text),
            'width': 100,
            'height': 200,
            'x_position': 10,
            'y_position': 20,
            'sub_url': '/sample-url',
            'deleted': False,
            'extra_field': 'extra'
        }
        with self.assertRaises(ValidationError):
            GetCardSchema(**invalid_data)


class TestPageSchemas(unittest.TestCase):
    def setUp(self):
        self.valid_rich_text = RichTextObject(
            rich_text_type="text",
            text={"content": "Sample content"},
            annotations={"bold": True, "italics": False, "underline": True, "text_size": 12}
        )
        self.paragraph_block = ParagraphBlockProperties(rich_text=self.valid_rich_text)

    def test_create_page_schema_valid(self):
        valid_data = {
            'uuid': 'page-uuid',
            'user_id': 1,
            'children': ['child-uuid-1'],
            'properties': TitleProperty(rich_text=self.valid_rich_text),
            'sub_url': '/page-url',
            'deleted': False
        }
        create_page = CreatePageSchema(**valid_data)
        self.assertEqual(create_page.sub_url, '/page-url')

    def test_create_page_schema_invalid_missing_sub_url(self):
        invalid_data = {
            'uuid': 'page-uuid',
            'user_id': 1,
            'children': ['child-uuid-1'],
            'properties': TitleProperty(rich_text=self.valid_rich_text),
            # 'sub_url' is missing
        }
        with self.assertRaises(ValidationError):
            CreatePageSchema(**invalid_data)

    def test_create_page_schema_invalid_extra_fields(self):
        invalid_data = {
            'uuid': 'page-uuid',
            'user_id': 1,
            'children': ['child-uuid-1'],
            'properties': TitleProperty(rich_text=self.valid_rich_text),
            'sub_url': '/page-url',
            'deleted': False,
            'extra_field': 'extra'
        }
        with self.assertRaises(ValidationError):
            CreatePageSchema(**invalid_data)


    def test_update_page_schema_valid(self):
        valid_data = {
            'uuid': 'page-uuid',
            'user_id': 1,
            'sub_url': '/new-page-url'
        }
        update_page = UpdatePageSchema(**valid_data)
        self.assertEqual(update_page.sub_url, '/new-page-url')

    def test_update_page_schema_invalid_no_fields(self):
        invalid_data = {
            'uuid': 'page-uuid',
            'user_id': 1
            # All optional fields are None
        }
        with self.assertRaises(ValidationError):
            UpdatePageSchema(**invalid_data)

    def test_update_page_schema_invalid_extra_fields(self):
        invalid_data = {
            'uuid': 'page-uuid',
            'user_id': 1,
            'sub_url': '/new-page-url',
            'extra_field': 'extra'
        }
        with self.assertRaises(ValidationError):
            UpdatePageSchema(**invalid_data)

    def test_get_page_schema_valid(self):
        valid_data = {
            'uuid': 'page-uuid',
            'user_id': 1,
            'children': ['child-uuid-1'],
            'properties': TitleProperty(rich_text=self.valid_rich_text),
            'sub_url': '/page-url',
            'deleted': False
        }
        get_page = GetPageSchema(**valid_data)
        self.assertEqual(get_page.properties.rich_text.text.content, "Sample content")

    def test_get_page_schema_invalid_extra_fields(self):
        invalid_data = {
            'uuid': 'page-uuid',
            'user_id': 1,
            'children': ['child-uuid-1'],
            'properties': TitleProperty(rich_text=self.valid_rich_text),
            'sub_url': '/page-url',
            'deleted': False,
            'extra_field': 'extra'

        }
        with self.assertRaises(ValidationError):
            GetPageSchema(**invalid_data)


class TestSpaceSchemas(unittest.TestCase):
    def setUp(self):
        self.valid_rich_text = RichTextObject(
            rich_text_type="text",
            text={"content": "Sample content"},
            annotations={"bold": True, "italics": False, "underline": True, "text_size": 12}
        )
        self.paragraph_block = ParagraphBlockProperties(rich_text=self.valid_rich_text)

    def test_create_space_schema_valid(self):
        valid_data = {
            'uuid': 'space-uuid',
            'user_id': 1,
            'children': ['child-uuid-1'],
            'properties': TitleProperty(rich_text=self.valid_rich_text),
            'sub_url': '/space-url',
            'deleted': False
        }
        create_space = CreateSpaceSchema(**valid_data)
        self.assertEqual(create_space.uuid, 'space-uuid')

    def test_create_space_schema_invalid_missing_properties(self):
        invalid_data = {
            'uuid': 'space-uuid',
            'user_id': 1,
            'children': ['child-uuid-1'],
            # 'properties' is missing
            'sub_url': '/space-url',
        }
        with self.assertRaises(ValidationError):
            CreateSpaceSchema(**invalid_data)

    def test_create_space_schema_invalid_extra_fields(self):
        invalid_data = {
            'uuid': 'space-uuid',
            'user_id': 1,
            'children': ['child-uuid-1'],
            'properties': TitleProperty(rich_text=self.valid_rich_text),
            'sub_url': '/space-url',
            'deleted': False,
            'extra': "extra_field"
        }
        with self.assertRaises(ValidationError):
            CreateSpaceSchema(**invalid_data)

    def test_update_space_schema_valid(self):
        valid_data = {
            'uuid': 'space-uuid',
            'user_id': 1,
            'deleted': True
        }
        update_space = UpdateSpaceSchema(**valid_data)
        self.assertTrue(update_space.deleted)

    def test_update_space_schema_invalid_no_fields(self):
        invalid_data = {
            'uuid': 'space-uuid',
            'user_id': 1
            # All optional fields are None
        }
        with self.assertRaises(ValidationError):
            UpdateSpaceSchema(**invalid_data)

    def test_update_space_schema_invalid_extra_fields(self):
        invalid_data = {
            'uuid': 'space-uuid',
            'user_id': 1,
            'deleted': True,
            'extra': 'extra_field'
        }
        with self.assertRaises(ValidationError):
            UpdateSpaceSchema(**invalid_data)

    def test_get_space_schema_valid(self):
        valid_data = {
            'uuid': 'space-uuid',
            'user_id': 1,
            'children': ['child-uuid-1'],
            'properties': TitleProperty(rich_text=self.valid_rich_text),
            'sub_url': '/space-url',
            'deleted': False
        }
        get_space = GetSpaceSchema(**valid_data)
        self.assertEqual(get_space.properties.rich_text.text.content, "Sample content")

    def test_get_space_schema_extra_fields_invalid(self):
        invalid_data = {
            'uuid': 'space-uuid',
            'user_id': 1,
            'children': ['child-uuid-1'],
            'properties': TitleProperty(rich_text=self.valid_rich_text),
            'sub_url': '/space-url',
            'deleted': False,
            'extra': "extra_field"
        }
        with self.assertRaises(ValidationError):
            GetSpaceSchema(**invalid_data)


class TestSiteSchemas(unittest.TestCase):
    def setUp(self):
        self.valid_rich_text = RichTextObject(
            rich_text_type="text",
            text={"content": "Sample content"},
            annotations={"bold": True, "italics": False, "underline": True, "text_size": 12}
        )
        property_data = {
            "rich_text": self.valid_rich_text
        }
        self.site_properties = SiteProperties(title=property_data, bio=property_data)

    def test_create_site_schema_valid(self):
        valid_data = {
            'uuid': 'site-uuid',
            'user_id': 1,
            'children': ['child-uuid-1'],
            'private_url': 'private-uuid',
            'public_url': 'public-uuid',
            'properties': self.site_properties
        }
        create_site = CreateSiteSchema(**valid_data)
        self.assertEqual(create_site.uuid, 'site-uuid')

    def test_create_site_schema_invalid_missing_properties(self):
        invalid_data = {
            'uuid': 'site-uuid',
            'user_id': 1,
            'children': ['child-uuid-1'],
            'private_url': 'private-uuid',
            'public_url': 'public-uuid',
            # 'properties' is missing
        }
        with self.assertRaises(ValidationError):
            CreateSiteSchema(**invalid_data)

    def test_create_site_schema_invalid_extra_fields(self):
        invalid_data = {
            'uuid': 'site-uuid',
            'user_id': 1,
            'children': ['child-uuid-1'],
            'private_url': 'private-uuid',
            'public_url': 'public-uuid',
            'properties': self.site_properties,
            'extra_field': 'extra'
        }
        with self.assertRaises(ValidationError):
            CreateSiteSchema(**invalid_data)

    def test_update_site_schema_valid(self):
        valid_data = {
            'uuid': 'site-uuid',
            'user_id': 1,
            'public_url': 'new-public-uuid'
        }
        update_site = UpdateSiteSchema(**valid_data)
        self.assertEqual(update_site.public_url, 'new-public-uuid')

    def test_update_site_schema_invalid_no_fields(self):
        invalid_data = {
            'uuid': 'site-uuid',
            'user_id': 1
            # All optional fields are None
        }
        with self.assertRaises(ValidationError):
            UpdateSiteSchema(**invalid_data)

    def test_update_site_schema_invalid_extra_fields(self):
        invalid_data = {
            'uuid': 'site-uuid',
            'user_id': 1,
            'public_url': 'new-public-uuid',
            'extra_field': 'extra'
        }
        with self.assertRaises(ValidationError):
            UpdateSiteSchema(**invalid_data)

    def test_get_site_schema_valid(self):
        valid_data = {
            'uuid': 'site-uuid',
            'user_id': 1,
            'children': ['child-uuid-1'],
            'private_url': 'private-uuid',
            'public_url': 'public-uuid',
            'properties': self.site_properties
        }
        get_site = GetSiteSchema(**valid_data)
        self.assertEqual(get_site.private_url, 'private-uuid')

    def test_get_site_schema_extra_fields_invalid(self):
        invalid_data = {
            'uuid': 'site-uuid',
            'user_id': 1,
            'children': ['child-uuid-1'],
            'private_url': 'private-uuid',
            'public_url': 'public-uuid',
            'extra_field': 'extra',
            'properties': self.site_properties
        }
        with self.assertRaises(ValidationError):
            GetSiteSchema(**invalid_data)


if __name__ == '__main__':
    unittest.main()