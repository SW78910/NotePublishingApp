import unittest
from sqlalchemy import Integer, String, ARRAY, Boolean, ForeignKey, CheckConstraint
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import relationship
from models.model_definition.block import Block
from server.tests.unittests.base_test import BaseTestCase


class TestBlockModel(BaseTestCase):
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


if __name__ == '__main__':
    unittest.main()