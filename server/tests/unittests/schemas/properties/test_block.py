from datetime import datetime
from pydantic import ValidationError
import unittest
from data_layer.schemas.components.properties.block import (
    RichTextObject, BlockPropertyBase, ParagraphBlockProperties, NumberedListBlockProperties,
    BulletedListBlockProperties, Heading1BlockProperties,
    Heading2BlockProperties, Heading3BlockProperties, EmbedLinkBlockProperties,
    InternalFileProperties, ExternalFileProperties, FileBlockProperties, BlockTypeEnum,
    BlockProperties
)


class TestBlockPropertyBase(unittest.TestCase):
    def test_extra_fields_forbidden(self):
        with self.assertRaises(ValidationError):
            BlockPropertyBase(extra_field="This should not be allowed")


# Unit Test for ParagraphBlockProperties
class TestParagraphBlockProperties(unittest.TestCase):
    def setUp(self):
        self.valid_rich_text = RichTextObject(
            rich_text_type="text",
            text={"content": "Sample content"},
            annotations={"bold": True, "italics": False, "underline": True, "text_size": 12}
        )

    def test_valid_paragraph_block(self):
        paragraph_block = ParagraphBlockProperties(rich_text=self.valid_rich_text)
        self.assertEqual(paragraph_block.rich_text.text.content, "Sample content")

    def test_invalid_paragraph_block_missing_rich_text(self):
        with self.assertRaises(ValidationError):
            ParagraphBlockProperties(rich_text=None)

    def test_invalid_extra_field(self):
        with self.assertRaises(ValidationError):
            ParagraphBlockProperties(rich_text=self.valid_rich_text, extra="extra")


# Unit Test for NumberedListBlockProperties
class TestNumberedListBlockProperties(unittest.TestCase):
    def setUp(self):
        self.valid_rich_text = RichTextObject(
            rich_text_type="text",
            text={"content": "Sample content"},
            annotations={"bold": True, "italics": False, "underline": True, "text_size": 12}
        )

    def test_valid_numbered_list_block(self):
        numbered_list_block = NumberedListBlockProperties(rich_text=self.valid_rich_text)
        self.assertEqual(numbered_list_block.rich_text.text.content, "Sample content")

    def test_invalid_extra_field(self):
        with self.assertRaises(ValidationError):
            NumberedListBlockProperties(rich_text=self.valid_rich_text, extra="extra")


# Unit Test for BulletedListBlockProperties
class TestBulletedListBlockProperties(unittest.TestCase):
    def setUp(self):
        self.valid_rich_text = RichTextObject(
            rich_text_type="text",
            text={"content": "Sample content"},
            annotations={"bold": True, "italics": False, "underline": True, "text_size": 12}
        )

    def test_valid_bulleted_list_block(self):
        bulleted_list_block = BulletedListBlockProperties(rich_text=self.valid_rich_text)
        self.assertEqual(bulleted_list_block.rich_text.text.content, "Sample content")

    def test_invalid_extra_field(self):
        with self.assertRaises(ValidationError):
            BulletedListBlockProperties(rich_text=self.valid_rich_text, extra="extra")


# Unit Test for Heading1BlockProperties
class TestHeading1BlockProperties(unittest.TestCase):
    def setUp(self):
        self.valid_rich_text = RichTextObject(
            rich_text_type="text",
            text={"content": "Heading 1 Content"},
            annotations={"bold": True, "italics": False, "underline": True, "text_size": 32}
        )

    def test_valid_heading1_block(self):
        heading1_block = Heading1BlockProperties(rich_text=self.valid_rich_text)
        self.assertEqual(heading1_block.rich_text.text.content, "Heading 1 Content")

    def test_invalid_extra_field(self):
        with self.assertRaises(ValidationError):
            Heading1BlockProperties(rich_text=self.valid_rich_text, extra="extra")


# Unit Test for Heading2BlockProperties
class TestHeading2BlockProperties(unittest.TestCase):
    def setUp(self):
        self.valid_rich_text = RichTextObject(
            rich_text_type="text",
            text={"content": "Heading 2 Content"},
            annotations={"bold": True, "italics": False, "underline": True, "text_size": 24}
        )

    def test_valid_heading2_block(self):
        heading2_block = Heading2BlockProperties(rich_text=self.valid_rich_text)
        self.assertEqual(heading2_block.rich_text.text.content, "Heading 2 Content")

    def test_invalid_extra_field(self):
        with self.assertRaises(ValidationError):
            Heading2BlockProperties(rich_text=self.valid_rich_text, extra="extra")


# Unit Test for Heading3BlockProperties
class TestHeading3BlockProperties(unittest.TestCase):
    def setUp(self):
        self.valid_rich_text = RichTextObject(
            rich_text_type="text",
            text={"content": "Heading 3 Content"},
            annotations={"bold": True, "italics": False, "underline": True, "text_size": 18}
        )

    def test_valid_heading3_block(self):
        heading3_block = Heading3BlockProperties(rich_text=self.valid_rich_text)
        self.assertEqual(heading3_block.rich_text.text.content, "Heading 3 Content")

    def test_invalid_extra_field(self):
        with self.assertRaises(ValidationError):
            Heading3BlockProperties(rich_text=self.valid_rich_text, extra="extra")


# Unit Test for EmbedLinkBlockProperties
class TestEmbedLinkBlockProperties(unittest.TestCase):
    def test_valid_embed_link(self):
        embed_link_block = EmbedLinkBlockProperties(url="https://embedlink.com/")
        self.assertEqual(str(embed_link_block.url), "https://embedlink.com/")

    def test_invalid_embed_link(self):
        with self.assertRaises(ValidationError):
            EmbedLinkBlockProperties(url="invalid-url")

    def test_invalid_extra_field(self):
        with self.assertRaises(ValidationError):
            EmbedLinkBlockProperties(url="https://embedlink.com/")


# Unit Test for InternalFileProperties
class TestInternalFileProperties(unittest.TestCase):
    def test_valid_internal_file(self):
        internal_file = InternalFileProperties(
            url="https://internal.com/file/",
            expiry_time=datetime.utcnow()
        )
        self.assertEqual(str(internal_file.url), "https://internal.com/file/")

    def test_invalid_internal_file_missing_expiry(self):
        with self.assertRaises(ValidationError):
            InternalFileProperties(url="https://internal.com/file", expiry_time=None)

    def test_invalid_extra_field(self):
        with self.assertRaises(ValidationError):
            InternalFileProperties(
                url="https://internal.com/file/",
                expiry_time=datetime.utcnow(),
                extra="extra"
            )


# Unit Test for ExternalFileProperties
class TestExternalFileProperties(unittest.TestCase):
    def test_valid_external_file(self):
        external_file = ExternalFileProperties(url="https://external.com/file/")
        self.assertEqual(str(external_file.url), "https://external.com/file/")

    def test_invalid_external_file(self):
        with self.assertRaises(ValidationError):
            ExternalFileProperties(url="invalid-url")

    def test_invalid_extra_field(self):
        with self.assertRaises(ValidationError):
            ExternalFileProperties(url="https://external.com/file/", extra="extra")


# Unit Test for FileBlockProperties
class TestFileBlockProperties(unittest.TestCase):
    def setUp(self):
        self.valid_internal_file = InternalFileProperties(
            url="https://internal.com/file/",
            expiry_time=datetime.utcnow()
        )
        self.valid_external_file = ExternalFileProperties(
            url="https://external.com/file/"
        )

    def test_valid_internal_file_block(self):
        file_block = FileBlockProperties(
            type="internal",
            internal=self.valid_internal_file,
            name="Internal File"
        )
        self.assertEqual(file_block.type, "internal")
        self.assertEqual(str(file_block.internal.url), "https://internal.com/file/")

    def test_valid_external_file_block(self):
        file_block = FileBlockProperties(
            type="external",
            external=self.valid_external_file,
            name="External File"
        )
        self.assertEqual(file_block.type, "external")
        self.assertEqual(str(file_block.external.url), "https://external.com/file/")

    def test_invalid_file_block_with_both_internal_and_external(self):
        with self.assertRaises(ValidationError):
            FileBlockProperties(
                type="internal",
                internal=self.valid_internal_file,
                external=self.valid_external_file,
                name="Invalid File Block"
            )

    def test_invalid_file_block_without_type(self):
        with self.assertRaises(ValidationError):
            FileBlockProperties(
                internal=self.valid_internal_file,
                name="File without type"
            )

    def test_invalid_extra_fields(self):
        with self.assertRaises(ValidationError):
            FileBlockProperties(
                type="internal",
                internal=self.valid_internal_file,
                name="Internal File",
                extra="extra"
            )


# Test Enum BlockTypeEnum
class TestBlockTypeEnum(unittest.TestCase):
    def test_valid_block_type_enum(self):
        self.assertEqual(BlockTypeEnum.paragraph.value, "paragraph")
        self.assertEqual(BlockTypeEnum.numbered_list.value, "numbered_list")

    def test_invalid_block_type_enum(self):
        with self.assertRaises(AttributeError):
            invalid_type = BlockTypeEnum.invalid_type


# Test for BlockProperties
class TestBlockProperties(unittest.TestCase):
    def setUp(self):
        self.valid_rich_text = RichTextObject(
            rich_text_type="text",
            text={"content": "Sample content"},
            annotations={"bold": True, "italics": False, "underline": True, "text_size": 12}
        )

        self.valid_paragraph_block = ParagraphBlockProperties(rich_text=self.valid_rich_text)

    def test_get_property_class_paragraph(self):
        self.assertEqual(
            BlockProperties.get_property_class(BlockTypeEnum.paragraph.value),
            ParagraphBlockProperties
        )

    def test_validate_properties_valid(self):
        block_data = {
            "type": BlockTypeEnum.paragraph.value,
            "properties": self.valid_paragraph_block.model_dump()
        }
        block = BlockProperties.model_validate(block_data)
        self.assertEqual(block.type, BlockTypeEnum.paragraph)
        self.assertEqual(block.properties.rich_text.text.content, "Sample content")

    def test_validate_properties_missing_data(self):
        with self.assertRaises(ValueError) as context:
            BlockProperties.model_validate({"type": BlockTypeEnum.paragraph})
        self.assertIn("Both 'type' and 'properties' must be provided", str(context.exception))

    def test_validate_properties_wrong_structure(self):
        block_data = {
            "type": BlockTypeEnum.paragraph.value,
            "properties": {"invalid_field": "some_value"}
        }
        with self.assertRaises(ValueError) as context:
            BlockProperties.model_validate(block_data)
        self.assertIn("Invalid properties for paragraph", str(context.exception))

    def test_validate_properties_extra_fields(self):
        block_data = {
            "type": BlockTypeEnum.paragraph.value,
            "properties": self.valid_paragraph_block.model_dump(),
            "extra": "extra"
        }

        with self.assertRaises(ValidationError):
            BlockProperties.model_validate(block_data)


if __name__ == '__main__':
    unittest.main()
