import unittest
from sqlalchemy import Integer, String, ARRAY, Boolean
from unittest.mock import Mock
from models.model_definition.site import Site, SiteModel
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
        self.assertTrue(hasattr(Site, 'pages'))

        self.assertIsInstance(Site.id.type, Integer)
        self.assertIsInstance(Site.uuid.type, String)
        self.assertIsInstance(Site.user_id.type, String)
        self.assertIsInstance(Site.children.type, ARRAY)
        self.assertIsInstance(Site.private_url.type, String)
        self.assertIsInstance(Site.public_url.type, String)
        self.assertIsInstance(Site.deleted.type, Boolean)

        self.assertTrue(Site.id.primary_key)
        self.assertTrue(Site.uuid.unique)
        self.assertFalse(Site.uuid.nullable)
        self.assertFalse(Site.user_id.nullable)
        self.assertFalse(Site.children.nullable)
        self.assertFalse(Site.private_url.nullable)
        self.assertFalse(Site.public_url.nullable)

    def test_site_repr(self):
        site = Site(uuid='test-uuid', user_id='user-id')
        self.assertEqual(repr(site), "<Site(uuid=test-uuid, user_id=user-id)>")

    def test_site_model_init(self):
        session = Mock()
        site_model = SiteModel(session)
        self.assertEqual(site_model.session, session)
        self.assertEqual(site_model.model, Site)


if __name__ == '__main__':
    unittest.main()