import unittest
from sqlalchemy import Integer, String, ARRAY, Boolean
from sqlalchemy.dialects.postgresql import JSONB
from data_layer.models.model_definition import Page
from server.tests.unittests.setup_models import SetupModels


class TestPageModel(SetupModels):
    def test_page_model_definition(self):
        self.assertEqual(Page.__tablename__, 'page')

        self.assertTrue(hasattr(Page, 'id'))
        self.assertTrue(hasattr(Page, 'uuid'))
        self.assertTrue(hasattr(Page, 'children'))
        self.assertTrue(hasattr(Page, 'properties'))
        self.assertTrue(hasattr(Page, 'sub_url'))
        self.assertTrue(hasattr(Page, 'deleted'))

        self.assertIsInstance(Page.id.type, Integer)
        self.assertIsInstance(Page.uuid.type, String)
        self.assertIsInstance(Page.children.type, ARRAY)
        self.assertIsInstance(Page.properties.type, JSONB)
        self.assertIsInstance(Page.sub_url.type, String)
        self.assertIsInstance(Page.deleted.type, Boolean)

        # Test unique constraints
        self.assertTrue(Page.uuid.unique)

        # Test default value
        self.assertFalse(Page.deleted.default.arg)

        # Test primary key
        self.assertTrue(Page.id.primary_key)


if __name__ == '__main__':
    unittest.main()
