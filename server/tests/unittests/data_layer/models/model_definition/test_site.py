import unittest
from sqlalchemy import Integer, String, ARRAY, Boolean, JSON
from data_layer.models.model_definition.site import Site
from server.tests.unittests.setup_models import SetupModels


class TestSiteModel(SetupModels):
    def test_site_model_definition(self):
        self.assertEqual(Site.__tablename__, 'site')

        self.assertTrue(hasattr(Site, 'id'))
        self.assertTrue(hasattr(Site, 'uuid'))
        self.assertTrue(hasattr(Site, 'user_id'))
        self.assertTrue(hasattr(Site, 'children'))
        self.assertTrue(hasattr(Site, 'private_url'))
        self.assertTrue(hasattr(Site, 'public_url'))
        self.assertTrue(hasattr(Site, 'properties'))

        self.assertIsInstance(Site.id.type, Integer)
        self.assertIsInstance(Site.uuid.type, String)
        self.assertIsInstance(Site.user_id.type, Integer)
        self.assertIsInstance(Site.children.type, ARRAY)
        self.assertIsInstance(Site.private_url.type, String)
        self.assertIsInstance(Site.public_url.type, String)
        self.assertIsInstance(Site.properties.type, JSON)

        # Test unique constraints
        self.assertTrue(Site.uuid.unique)
        self.assertTrue(Site.user_id.unique)
        self.assertTrue(Site.private_url.unique)
        self.assertTrue(Site.public_url.unique)

        # Test primary key
        self.assertTrue(Site.id.primary_key)

        # Test foreign key
        self.assertIsInstance(Site.user_id.foreign_keys, set)
        foreign_key = next(iter(Site.user_id.foreign_keys))
        self.assertEqual(foreign_key.column.table.name, 'user')
        self.assertEqual(foreign_key.column.name, 'id')

        # Test relationship
        self.assertTrue(hasattr(Site.user, 'property'))
        relationship_args = Site.user.property
        self.assertEqual(relationship_args.back_populates, 'site')
        self.assertTrue(relationship_args.single_parent)

        # Collect indexes and check their existence
        indexes = {index.name: index for index in Site.__table__.indexes}

        self.assertIn('ix_site_uuid', indexes)
        self.assertIn('ix_site_user_id', indexes)

        # Check the index columns directly
        self.assertEqual(indexes['ix_site_uuid'].columns.keys(), ['uuid'])
        self.assertEqual(indexes['ix_site_user_id'].columns.keys(), ['user_id'])


if __name__ == '__main__':
    unittest.main()
