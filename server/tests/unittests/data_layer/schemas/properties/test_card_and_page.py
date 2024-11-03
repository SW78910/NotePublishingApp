import unittest
from pydantic import ValidationError
from data_layer.schemas.components.properties.rich_text import RichTextObject, Text, Annotations, RichTextTypeEnum
from data_layer.schemas.components.properties.space_page_card import TitleProperty, SpacePageCardProperties


class TestTitleProperty(unittest.TestCase):
    def setUp(self):
        self.valid_text = Text(content="Title content", link="https://example.com")
        self.valid_annotations = Annotations(bold=True, italics=False, underline=True, text_size=32)
        self.valid_rich_text = RichTextObject(
            rich_text_type=RichTextTypeEnum.TEXT_TYPE,
            text=self.valid_text,
            annotations=self.valid_annotations
        )
        self.valid_title_property = TitleProperty(rich_text=self.valid_rich_text)

    def test_valid_title_property(self):
        self.assertEqual(self.valid_title_property.rich_text.text.content, "Title content")
        self.assertEqual(self.valid_title_property.rich_text.annotations.text_size, 32)

    def test_invalid_title_property_missing_rich_text(self):
        with self.assertRaises(ValidationError):
            TitleProperty(rich_text=None)

    def test_invalid_extra_fields(self):
        with self.assertRaises(ValidationError):
            TitleProperty(rich_text=self.valid_rich_text, extra="extra")


if __name__ == '__main__':
    unittest.main()