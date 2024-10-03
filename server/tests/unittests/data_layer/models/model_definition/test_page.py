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

        # Test foreign key
        self.assertIsInstance(Page.user_id.foreign_keys, set)
        foreign_key = next(iter(Page.user_id.foreign_keys))
        self.assertEqual(foreign_key.column.table.name, 'user')
        self.assertEqual(foreign_key.column.name, 'id')

        # Test relationship
        self.assertTrue(hasattr(Page.user, 'property'))
        relationship_args = Page.user.property
        self.assertEqual(relationship_args.back_populates, 'pages')
        self.assertTrue(relationship_args.single_parent)

        # Collect indexes and check their existence
        indexes = {index.name: index for index in Page.__table__.indexes}

        self.assertIn('ix_page_uuid', indexes)
        self.assertIn('ix_page_user_id', indexes)

        # Check the index columns directly
        self.assertEqual(indexes['ix_page_uuid'].columns.keys(), ['uuid'])
        self.assertEqual(indexes['ix_page_user_id'].columns.keys(), ['user_id'])


if __name__ == '__main__':
    unittest.main()
