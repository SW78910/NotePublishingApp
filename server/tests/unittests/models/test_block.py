import unittest
from sqlalchemy import Column, Integer, String, ARRAY, Boolean, ForeignKey
from sqlalchemy.dialects.postgresql import JSONB
from unittest.mock import Mock, patch
from models.block import Block, BlockModel  # Replace 'your_module' with the actual module name
from server.tests.unittests.base_test import BaseTestCase


class TestBlockModel(BaseTestCase):
    def test_block_model_definition(self):
        # Test the Block model definition
        self.assertEqual(Block.__tablename__, 'block')
        self.assertTrue(hasattr(Block, 'id'))
        self.assertTrue(hasattr(Block, 'uuid'))
        self.assertTrue(hasattr(Block, 'parent'))
        self.assertTrue(hasattr(Block, 'properties'))
        self.assertTrue(hasattr(Block, 'children'))
        self.assertTrue(hasattr(Block, 'deleted'))
        self.assertTrue(hasattr(Block, 'card'))

        # Check column types
        self.assertIsInstance(Block.id.type, Integer)
        self.assertIsInstance(Block.uuid.type, String)
        self.assertIsInstance(Block.parent.type, String)
        self.assertIsInstance(Block.properties.type, JSONB)
        self.assertIsInstance(Block.children.type, ARRAY)
        self.assertIsInstance(Block.deleted.type, Boolean)

        # Check constraints
        self.assertTrue(Block.id.primary_key)
        self.assertTrue(Block.uuid.unique)
        self.assertFalse(Block.uuid.nullable)
        self.assertFalse(Block.parent.nullable)
        self.assertFalse(Block.properties.nullable)
        self.assertFalse(Block.children.nullable)

    def test_block_repr(self):
        # Test the __repr__ method of Block
        block = Block(uuid='test-uuid', parent='parent-uuid')
        self.assertEqual(repr(block), "<Block(uuid=test-uuid, parent=parent-uuid)>")

    def test_block_model_init(self):
        session = Mock()
        block_model = BlockModel(session)

        self.assertEqual(block_model.session, session)
        self.assertEqual(block_model.model, Block)


if __name__ == '__main__':
    unittest.main()