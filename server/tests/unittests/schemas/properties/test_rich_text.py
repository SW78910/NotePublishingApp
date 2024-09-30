import unittest
from pydantic import ValidationError
from data_layer.schemas.components.properties.rich_text import Text, Annotations, RichTextObject, RichTextTypeEnum


class TestRichTextEnum(unittest.TestCase):
    def test_enum(self):
        test_enum = RichTextTypeEnum.TEXT_TYPE
        self.assertEqual(test_enum.value, "text")


class TestTextModel(unittest.TestCase):

    def test_valid_text(self):
        # Valid Text instance with content and link
        valid_data = {
            'content': 'Hello, world!',
            'link': 'https://example.com/'
        }
        text = Text(**valid_data)
        self.assertEqual(text.content, 'Hello, world!')
        self.assertEqual(str(text.link), 'https://example.com/')

    def test_valid_text_without_link(self):
        # Valid Text instance with content only
        valid_data = {
            'content': 'Just content here.'
        }
        text = Text(**valid_data)
        self.assertEqual(text.content, 'Just content here.')
        self.assertIsNone(text.link)

    def test_invalid_text_missing_content(self):
        # Invalid Text instance missing 'content'
        invalid_data = {
            'link': 'https://example.com'
        }
        with self.assertRaises(ValidationError):
            Text(**invalid_data)

    def test_invalid_text_bad_link(self):
        # Invalid Text instance with malformed link
        invalid_data = {
            'content': 'Click this link!',
            'link': 'not a valid url'
        }
        with self.assertRaises(ValidationError):
            Text(**invalid_data)

    def test_invalid_text_extra_field(self):
        # Invalid Text instance with extra field
        invalid_data = {
            'content': 'Hello, world!',
            'link': 'https://example.com',
            'extra_field': 'Not allowed'
        }
        with self.assertRaises(ValidationError):
            Text(**invalid_data)


class TestAnnotationsModel(unittest.TestCase):

    def test_valid_annotations(self):
        # Valid Annotations instance
        valid_data = {
            'bold': True,
            'italics': False,
            'underline': True,
            'text_size': 12
        }
        annotations = Annotations(**valid_data)
        self.assertTrue(annotations.bold)
        self.assertFalse(annotations.italics)
        self.assertTrue(annotations.underline)
        self.assertEqual(annotations.text_size, 12)

    def test_invalid_annotations_missing_field(self):
        # Invalid Annotations instance missing 'underline'
        invalid_data = {
            'bold': True,
            'italics': False,
            'text_size': 12
        }
        with self.assertRaises(ValidationError):
            Annotations(**invalid_data)

    def test_invalid_annotations_text_size_too_small(self):
        # Invalid Annotations with text_size <= 8
        invalid_data = {
            'bold': False,
            'italics': True,
            'underline': False,
            'text_size': 8
        }
        with self.assertRaises(ValidationError):
            Annotations(**invalid_data)

    def test_invalid_annotations_non_boolean(self):
        # Invalid Annotations with non-boolean 'bold'
        invalid_data = {
            'bold': 'string',
            'italics': False,
            'underline': True,
            'text_size': 14
        }
        with self.assertRaises(ValidationError):
            Annotations(**invalid_data)

    def test_invalid_annotations_extra_field(self):
        # Invalid Annotations with extra field
        invalid_data = {
            'bold': True,
            'italics': False,
            'underline': True,
            'text_size': 12,
            'color': 'blue'
        }
        with self.assertRaises(ValidationError):
            Annotations(**invalid_data)


class TestRichTextObjectModel(unittest.TestCase):

    def test_valid_rich_text_object(self):
        # Valid RichTextObject instance
        valid_data = {
            'rich_text_type': 'text',
            'text': {
                'content': 'Hello, world!',
                'link': 'https://example.com/'
            },
            'annotations': {
                'bold': True,
                'italics': False,
                'underline': False,
                'text_size': 14
            }
        }
        rto = RichTextObject(**valid_data)
        self.assertEqual(rto.rich_text_type, RichTextTypeEnum.TEXT_TYPE)
        self.assertEqual(rto.text.content, 'Hello, world!')
        self.assertEqual(str(rto.text.link), 'https://example.com/')
        self.assertTrue(rto.annotations.bold)
        self.assertEqual(rto.annotations.text_size, 14)

    def test_invalid_rich_text_object_missing_annotations(self):
        # Invalid RichTextObject missing 'annotations'
        invalid_data = {
            'rich_text_type': 'text',
            'text': {
                'content': 'Missing annotations.'
            }
        }
        with self.assertRaises(ValidationError):
            RichTextObject(**invalid_data)

    def test_invalid_rich_text_object_bad_text(self):
        # Invalid RichTextObject with invalid 'text'
        invalid_data = {
            'rich_text_type': 'text',
            'text': {
                'link': 'https://example.com'  # Missing 'content'
            },
            'annotations': {
                'bold': True,
                'italics': True,
                'underline': False,
                'text_size': 12
            }
        }
        with self.assertRaises(ValidationError):
            RichTextObject(**invalid_data)

    def test_invalid_rich_text_object_bad_annotations(self):
        # Invalid RichTextObject with invalid 'annotations'
        invalid_data = {
            'rich_text_type': 'text',
            'text': {
                'content': 'Valid text.'
            },
            'annotations': {
                'bold': True,
                'italics': False,
                'underline': False,
                'text_size': 8  # Invalid text_size
            }
        }
        with self.assertRaises(ValidationError):
            RichTextObject(**invalid_data)

    def test_invalid_rich_text_object_wrong_type(self):
        # Invalid RichTextObject with incorrect 'rich_text_type'
        invalid_data = {
            'rich_text_type': 'invalid_type',
            'text': {
                'content': 'Hello, world!'
            },
            'annotations': {
                'bold': False,
                'italics': True,
                'underline': True,
                'text_size': 12
            }
        }
        with self.assertRaises(ValidationError):
            RichTextObject(**invalid_data)

    def test_invalid_rich_text_object_extra_field(self):
        # Invalid RichTextObject with extra field
        invalid_data = {
            'rich_text_type': 'text',
            'text': {
                'content': 'Hello, world!'
            },
            'annotations': {
                'bold': True,
                'italics': False,
                'underline': True,
                'text_size': 12
            },
            'extra_field': 'Not allowed'
        }
        with self.assertRaises(ValidationError):
            RichTextObject(**invalid_data)


if __name__ == '__main__':
    unittest.main()
