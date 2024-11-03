import unittest
from sqlalchemy import Integer, String, ARRAY, Boolean, ForeignKey, Index
from sqlalchemy.dialects.postgresql import JSONB
from data_layer.models.model_definition import Space
from server.tests.unittests.setup_models import SetupModels


class TestSpaceModel(SetupModels):
    def test_space_model_definition(self):
        # Test table name
        self.assertEqual(Space.__tablename__, 'space')

        # Test column attributes
        self.assertTrue(hasattr(Space, 'id'))
        self.assertTrue(hasattr(Space, 'uuid'))
        self.assertTrue(hasattr(Space, 'user_id'))
        self.assertTrue(hasattr(Space, 'children'))
        self.assertTrue(hasattr(Space, 'properties'))
        self.assertTrue(hasattr(Space, 'sub_url'))
        self.assertTrue(hasattr(Space, 'deleted'))

        # Test column types
        self.assertIsInstance(Space.id.type, Integer)
        self.assertIsInstance(Space.uuid.type, String)
        self.assertIsInstance(Space.user_id.type, Integer)
        self.assertIsInstance(Space.children.type, ARRAY)
        self.assertIsInstance(Space.properties.type, JSONB)
        self.assertIsInstance(Space.sub_url.type, String)
        self.assertIsInstance(Space.deleted.type, Boolean)

        # Test unique constraint
        self.assertTrue(Space.uuid.unique)

        # Test default value for deleted
        self.assertFalse(Space.deleted.default.arg)

        # Test primary key
        self.assertTrue(Space.id.primary_key)

        # Test foreign key
        self.assertIsInstance(Space.user_id.foreign_keys, set)
        foreign_key = next(iter(Space.user_id.foreign_keys))
        self.assertEqual(foreign_key.column.table.name, 'user')
        self.assertEqual(foreign_key.column.name, 'id')

        # Test relationship
        self.assertTrue(hasattr(Space.user, 'property'))
        relationship_args = Space.user.property
        self.assertEqual(relationship_args.back_populates, 'spaces')
        self.assertTrue(relationship_args.single_parent)

        # Collect indexes and check their existence
        indexes = {index.name: index for index in Space.__table__.indexes}

        self.assertIn('ix_space_uuid', indexes)
        self.assertIn('ix_space_user_id', indexes)

        # Check the index columns directly
        self.assertEqual(indexes['ix_space_uuid'].columns.keys(), ['uuid'])
        self.assertEqual(indexes['ix_space_user_id'].columns.keys(), ['user_id'])


if __name__ == '__main__':
    unittest.main()
