import unittest
from sqlalchemy import Column, Integer, String, ARRAY, Boolean, ForeignKey
from sqlalchemy.dialects.postgresql import JSONB
from unittest.mock import Mock
from models.page import Page, PageModel
from server.tests.unittests.base_test import BaseTestCase

class TestPageModel(BaseTestCase):
    def test_page_model_definition(self):
        self.assertEqual(Page.__tablename__, 'page')
        self.assertTrue(hasattr(Page, 'id'))
        self.assertTrue(hasattr(Page, 'uuid'))
        self.assertTrue(hasattr(Page, 'parent'))
        self.assertTrue(hasattr(Page, 'children'))
        self.assertTrue(hasattr(Page, 'properties'))
        self.assertTrue(hasattr(Page, 'sub_url'))
        self.assertTrue(hasattr(Page, 'deleted'))
        self.assertTrue(hasattr(Page, 'site'))
        self.assertTrue(hasattr(Page, 'cards'))

        self.assertIsInstance(Page.id.type, Integer)
        self.assertIsInstance(Page.uuid.type, String)
        self.assertIsInstance(Page.parent.type, String)
        self.assertIsInstance(Page.children.type, ARRAY)
        self.assertIsInstance(Page.properties.type, JSONB)
        self.assertIsInstance(Page.sub_url.type, String)
        self.assertIsInstance(Page.deleted.type, Boolean)

        self.assertTrue(Page.id.primary_key)
        self.assertTrue(Page.uuid.unique)
        self.assertFalse(Page.uuid.nullable)
        self.assertFalse(Page.parent.nullable)
        self.assertFalse(Page.children.nullable)
        self.assertFalse(Page.properties.nullable)
        self.assertFalse(Page.sub_url.nullable)

    def test_page_repr(self):
        page = Page(uuid='test-uuid', parent='parent-uuid')
        self.assertEqual(repr(page), "<Page(uuid=test-uuid, parent=parent-uuid)>")

    def test_page_model_init(self):
        session = Mock()
        page_model = PageModel(session)
        self.assertEqual(page_model.session, session)
        self.assertEqual(page_model.model, Page)


if __name__ == '__main__':
    unittest.main()