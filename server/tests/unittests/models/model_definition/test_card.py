import unittest
from sqlalchemy import Integer, String, ARRAY, Boolean
from sqlalchemy.dialects.postgresql import JSONB
from unittest.mock import Mock
from models.model_definition.card import Card
from server.tests.unittests.base_test import BaseTestCase


class TestCardModel(BaseTestCase):
    def test_card_model_definition(self):
        self.assertEqual(Card.__tablename__, 'cards')
        self.assertTrue(hasattr(Card, 'id'))
        self.assertTrue(hasattr(Card, 'uuid'))
        self.assertTrue(hasattr(Card, 'children'))
        self.assertTrue(hasattr(Card, 'properties'))
        self.assertTrue(hasattr(Card, 'width'))
        self.assertTrue(hasattr(Card, 'height'))
        self.assertTrue(hasattr(Card, 'x_position'))
        self.assertTrue(hasattr(Card, 'y_position'))
        self.assertTrue(hasattr(Card, 'sub_url'))
        self.assertTrue(hasattr(Card, 'deleted'))

        self.assertIsInstance(Card.id.type, Integer)
        self.assertIsInstance(Card.uuid.type, String)
        self.assertIsInstance(Card.children.type, ARRAY)
        self.assertIsInstance(Card.properties.type, JSONB)
        self.assertIsInstance(Card.width.type, Integer)
        self.assertIsInstance(Card.height.type, Integer)
        self.assertIsInstance(Card.x_position.type, Integer)
        self.assertIsInstance(Card.y_position.type, Integer)
        self.assertIsInstance(Card.sub_url.type, String)
        self.assertIsInstance(Card.deleted.type, Boolean)


if __name__ == '__main__':
    unittest.main()
