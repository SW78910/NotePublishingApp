import unittest
from sqlalchemy import Integer, String, ARRAY, Boolean
from sqlalchemy.dialects.postgresql import JSONB
from data_layer.models.model_definition import Block
from server.tests.unittests.setup_models import SetupModels


class TestBlockModel(SetupModels):
    def test_block_model_definition(self):
        self.assertEqual(Block.__tablename__, 'block')

        self.assertTrue(hasattr(Block, 'id'))
        self.assertTrue(hasattr(Block, 'uuid'))
        self.assertTrue(hasattr(Block, 'properties'))
        self.assertTrue(hasattr(Block, 'children'))
        self.assertTrue(hasattr(Block, 'deleted'))

        self.assertIsInstance(Block.id.type, Integer)
        self.assertIsInstance(Block.uuid.type, String)
        self.assertIsInstance(Block.properties.type, JSONB)
        self.assertIsInstance(Block.children.type, ARRAY)
        self.assertIsInstance(Block.deleted.type, Boolean)

        # Test unique constraints
        self.assertTrue(Block.uuid.unique)

        # Test default value
        self.assertFalse(Block.deleted.default.arg)

        # Test primary key
        self.assertTrue(Block.id.primary_key)

        # Test foreign key
        self.assertIsInstance(Block.user_id.foreign_keys, set)
        foreign_key = next(iter(Block.user_id.foreign_keys))
        self.assertEqual(foreign_key.column.table.name, 'user')
        self.assertEqual(foreign_key.column.name, 'id')

        # Test relationship
        self.assertTrue(hasattr(Block.user, 'property'))
        relationship_args = Block.user.property
        self.assertEqual(relationship_args.back_populates, 'blocks')
        self.assertTrue(relationship_args.single_parent)

        # Collect indexes and check their existence
        indexes = {index.name: index for index in Block.__table__.indexes}

        # self.assertIn('ix_block_uuid', indexes)
        # self.assertIn('ix_block_user_id', indexes)
        #
        # # Check the index columns directly
        # self.assertEqual(indexes['ix_block_uuid'].columns.keys(), ['uuid'])
        # self.assertEqual(indexes['ix_block_user_id'].columns.keys(), ['user_id'])


if __name__ == '__main__':
    unittest.main()