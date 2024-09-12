import unittest
from sqlalchemy import Integer, String, ARRAY, Boolean
from unittest.mock import Mock
from models.model_definition.site import Site
from server.tests.unittests.base_test import BaseTestCase


class TestSiteModel(BaseTestCase):
    def test_site_model_definition(self):
        self.assertEqual(Site.__tablename__, 'site')
        self.assertTrue(hasattr(Site, 'id'))
        self.assertTrue(hasattr(Site, 'uuid'))
        self.assertTrue(hasattr(Site, 'user_id'))
        self.assertTrue(hasattr(Site, 'children'))
        self.assertTrue(hasattr(Site, 'private_url'))
        self.assertTrue(hasattr(Site, 'public_url'))
        self.assertTrue(hasattr(Site, 'deleted'))

        self.assertIsInstance(Site.id.type, Integer)
        self.assertIsInstance(Site.uuid.type, String)
        self.assertIsInstance(Site.user_id.type, String)
        self.assertIsInstance(Site.children.type, ARRAY)
        self.assertIsInstance(Site.private_url.type, String)
        self.assertIsInstance(Site.public_url.type, String)
        self.assertIsInstance(Site.deleted.type, Boolean)


if __name__ == '__main__':
    unittest.main()
