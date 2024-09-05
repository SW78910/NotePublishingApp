import unittest
from sqlalchemy import Column, Integer, String, ARRAY, Boolean, ForeignKey
from sqlalchemy.dialects.postgresql import JSONB
from unittest.mock import Mock
from models.card import Card, CardModel
from server.tests.unittests.base_test import BaseTestCase


class TestCardModel(BaseTestCase):
    def test_card_model_definition(self):
        self.assertEqual(Card.__tablename__, 'cards')
        self.assertTrue(hasattr(Card, 'id'))
        self.assertTrue(hasattr(Card, 'uuid'))
        self.assertTrue(hasattr(Card, 'parent'))
        self.assertTrue(hasattr(Card, 'children'))
        self.assertTrue(hasattr(Card, 'properties'))
        self.assertTrue(hasattr(Card, 'width'))
        self.assertTrue(hasattr(Card, 'height'))
        self.assertTrue(hasattr(Card, 'x_position'))
        self.assertTrue(hasattr(Card, 'y_position'))
        self.assertTrue(hasattr(Card, 'sub_url'))
        self.assertTrue(hasattr(Card, 'deleted'))
        self.assertTrue(hasattr(Card, 'page'))
        self.assertTrue(hasattr(Card, 'blocks'))

        self.assertIsInstance(Card.id.type, Integer)
        self.assertIsInstance(Card.uuid.type, String)
        self.assertIsInstance(Card.parent.type, String)
        self.assertIsInstance(Card.children.type, ARRAY)
        self.assertIsInstance(Card.properties.type, JSONB)
        self.assertIsInstance(Card.width.type, Integer)
        self.assertIsInstance(Card.height.type, Integer)
        self.assertIsInstance(Card.x_position.type, Integer)
        self.assertIsInstance(Card.y_position.type, Integer)
        self.assertIsInstance(Card.sub_url.type, String)
        self.assertIsInstance(Card.deleted.type, Boolean)

        self.assertTrue(Card.id.primary_key)
        self.assertTrue(Card.uuid.unique)
        self.assertFalse(Card.uuid.nullable)
        self.assertFalse(Card.parent.nullable)
        self.assertFalse(Card.children.nullable)
        self.assertFalse(Card.properties.nullable)
        self.assertFalse(Card.width.nullable)
        self.assertFalse(Card.height.nullable)
        self.assertFalse(Card.x_position.nullable)
        self.assertFalse(Card.y_position.nullable)
        self.assertFalse(Card.sub_url.nullable)

    def test_card_repr(self):
        card = Card(uuid='test-uuid', parent='parent-uuid')
        self.assertEqual(repr(card), "<Card(uuid=test-uuid, parent=parent-uuid)>")

    def test_card_model_init(self):
        session = Mock()
        card_model = CardModel(session)
        self.assertEqual(card_model.session, session)
        self.assertEqual(card_model.model, Card)


if __name__ == '__main__':
    unittest.main()