import unittest
from unittest.mock import Mock, patch
from pydantic import ValidationError
from schemas.properties.rich_text import RichTextObject, Text, Annotations, RichTextTypeEnum
from schemas.properties.card_and_page import TitleProperty, PageCardProperties
from server.tests.unittests.base_test import BaseTestCase


class TestPageCardProperties(BaseTestCase):
    def test_page_card_properties_creation(self):
        properties = PageCardProperties()
        self.assertIsInstance(properties, PageCardProperties)


# Unit Test for TitleProperty
class TestTitleProperty(unittest.TestCase):
    def setUp(self):
        # Set up valid data for TitleProperty
        self.valid_text = Text(content="Title content", link="https://example.com")
        self.valid_annotations = Annotations(bold=True, italics=False, underline=True, text_size=32)
        self.valid_rich_text = RichTextObject(
            rich_text_type=RichTextTypeEnum.TEXT_TYPE,
            text=self.valid_text,
            annotations=self.valid_annotations
        )
        self.valid_title_property = TitleProperty(rich_text=self.valid_rich_text)

    def test_valid_title_property(self):
        # Test creating a valid TitleProperty
        self.assertEqual(self.valid_title_property.rich_text.text.content, "Title content")
        self.assertEqual(self.valid_title_property.rich_text.annotations.text_size, 32)

    def test_invalid_title_property_missing_rich_text(self):
        # Test missing rich_text field
        with self.assertRaises(ValidationError):
            TitleProperty(rich_text=None)


if __name__ == '__main__':
    unittest.main()