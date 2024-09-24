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


if __name__ == '__main__':
    unittest.main()