import unittest
from pydantic import ValidationError
from data_layer.schemas.properties.rich_text import Text, Annotations, RichTextObject, RichTextTypeEnum
from server.tests.unittests.base_test import BaseTestCase


class TestRichTextTypeEnum(BaseTestCase):
    def test_enum_values(self):
        self.assertEqual(RichTextTypeEnum.TEXT_TYPE.value, "text")

    def test_enum_comparison(self):
        self.assertEqual(RichTextTypeEnum.TEXT_TYPE, RichTextTypeEnum("text"))

    def test_invalid_enum_value(self):
        with self.assertRaises(ValueError):
            RichTextTypeEnum("invalid_type")


class TestText(BaseTestCase):
    def test_text_creation(self):
        text = Text(content="Sample content")
        self.assertEqual(text.content, "Sample content")
        self.assertIsNone(text.link)

    def test_text_with_link(self):
        text = Text(content="Sample content", link="https://example.com")
        self.assertEqual(text.content, "Sample content")
        self.assertEqual(str(text.link), "https://example.com/")

    def test_text_invalid_link(self):
        with self.assertRaises(ValidationError):
            Text(content="Sample content", link="not_a_valid_url")


class TestAnnotations(BaseTestCase):
    def test_annotations_creation(self):
        annotations = Annotations(bold=True, italics=False, underline=True, text_size=14)
        self.assertTrue(annotations.bold)
        self.assertFalse(annotations.italics)
        self.assertTrue(annotations.underline)
        self.assertEqual(annotations.text_size, 14)

    def test_annotations_default_values(self):
        with self.assertRaises(ValidationError):
            Annotations()

    def test_annotations_invalid_text_size(self):
        with self.assertRaises(ValidationError):
            Annotations(bold=True, italics=False, underline=True, text_size=-1)

    def test_annotations_invalid_type(self):
        with self.assertRaises(ValidationError):
            Annotations(bold="not_a_boolean", italics=False, underline=True, text_size=14)


class TestRichTextObject(BaseTestCase):
    def setUp(self):
        self.valid_text = Text(content="Sample content")
        self.valid_annotations = Annotations(bold=True, italics=False, underline=True, text_size=14)

    def test_rich_text_object_creation(self):
        rich_text = RichTextObject(
            rich_text_type=RichTextTypeEnum.TEXT_TYPE,
            text=self.valid_text,
            annotations=self.valid_annotations
        )
        self.assertEqual(rich_text.rich_text_type, RichTextTypeEnum.TEXT_TYPE)
        self.assertEqual(rich_text.text.content, "Sample content")
        self.assertTrue(rich_text.annotations.bold)
        self.assertEqual(rich_text.annotations.text_size, 14)

    def test_rich_text_object_invalid_type(self):
        with self.assertRaises(ValidationError):
            RichTextObject(
                rich_text_type="invalid_type",
                text=self.valid_text,
                annotations=self.valid_annotations
            )

    def test_rich_text_object_missing_fields(self):
        with self.assertRaises(ValidationError):
            RichTextObject(rich_text_type=RichTextTypeEnum.TEXT_TYPE)

    def test_rich_text_object_invalid_text(self):
        with self.assertRaises(ValidationError):
            RichTextObject(
                rich_text_type=RichTextTypeEnum.TEXT_TYPE,
                text="not_a_Text_object",
                annotations=self.valid_annotations
            )

    def test_rich_text_object_invalid_annotations(self):
        with self.assertRaises(ValidationError):
            RichTextObject(
                rich_text_type=RichTextTypeEnum.TEXT_TYPE,
                text=self.valid_text,
                annotations="not_an_Annotations_object"
            )


if __name__ == '__main__':
    unittest.main()