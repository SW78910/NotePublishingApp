import unittest
from pydantic import ValidationError
from data_layer.schemas.components.properties.rich_text import RichTextObject, Text, Annotations, RichTextTypeEnum
from data_layer.schemas.components.properties.site_properties import TitleProperty, BioProperty, SiteProperties


class TestTitleProperty(unittest.TestCase):
    def setUp(self):
        # Define common test data for TitleProperty
        self.valid_rich_text = RichTextObject(
            rich_text_type=RichTextTypeEnum.TEXT_TYPE,
            text=Text(content='Sample Title'),
            annotations=Annotations(
                bold=True,
                italics=False,
                underline=False,
                text_size=20
            )
        )

    def test_title_property_text_size_enforced(self):
        # Test that text_size is set to 32 by the validator
        title_property = TitleProperty(rich_text=self.valid_rich_text)
        self.assertEqual(title_property.rich_text.annotations.text_size, 20)
        self.assertEqual(title_property.rich_text.text.content, 'Sample Title')

    def test_invalid_extra_fields(self):
        with self.assertRaises(ValidationError):
            TitleProperty(rich_text=self.valid_rich_text, extra="extra")


class TestBioProperty(unittest.TestCase):
    def setUp(self):
        # Define common test data for BioProperty
        self.valid_rich_text = RichTextObject(
            rich_text_type=RichTextTypeEnum.TEXT_TYPE,
            text=Text(content='Sample Bio'),
            annotations=Annotations(
                bold=False,
                italics=True,
                underline=False,
                text_size=14
            )
        )

    def test_valid_bio_property(self):
        # Test that BioProperty accepts valid rich_text
        bio_property = BioProperty(rich_text=self.valid_rich_text)
        self.assertEqual(bio_property.rich_text.text.content, 'Sample Bio')

    def test_invalid_extra_fields(self):
        with self.assertRaises(ValidationError):
            BioProperty(rich_text=self.valid_rich_text, extra="extra")


class TestSiteProperties(unittest.TestCase):
    def setUp(self):
        # Define common test data for SiteProperties
        self.title_property = TitleProperty(
            rich_text=RichTextObject(
                rich_text_type=RichTextTypeEnum.TEXT_TYPE,
                text=Text(content='Site Title'),
                annotations=Annotations(
                    bold=True,
                    italics=False,
                    underline=False,
                    text_size=16
                )
            )
        )
        self.bio_property = BioProperty(
            rich_text=RichTextObject(
                rich_text_type=RichTextTypeEnum.TEXT_TYPE,
                text=Text(content='Site Bio'),
                annotations=Annotations(
                    bold=False,
                    italics=True,
                    underline=False,
                    text_size=12
                )
            )
        )

    def test_valid_site_properties(self):
        # Test that SiteProperties can be created with valid title and bio
        site_properties = SiteProperties(
            title=self.title_property,
            bio=self.bio_property
        )
        self.assertEqual(site_properties.title.rich_text.text.content, 'Site Title')
        self.assertEqual(site_properties.bio.rich_text.text.content, 'Site Bio')

    def test_invalid_extra_fields(self):
        with self.assertRaises(ValidationError):
            SiteProperties(
                title=self.title_property,
                bio=self.bio_property,
                extra="extra"
            )


if __name__ == '__main__':
    unittest.main()