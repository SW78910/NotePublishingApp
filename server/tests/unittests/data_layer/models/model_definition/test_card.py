import unittest
from sqlalchemy import Integer, String, ARRAY, Boolean
from sqlalchemy.dialects.postgresql import JSONB
from data_layer.models.model_definition import Card
from server.tests.unittests.setup_models import SetupModels


class TestCardModel(SetupModels):
    def test_card_model_definition(self):
        self.assertEqual(Card.__tablename__, 'card')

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

        # Test unique constraints
        self.assertTrue(Card.uuid.unique)

        # Test default value
        self.assertFalse(Card.deleted.default.arg)

        # Test primary key
        self.assertTrue(Card.id.primary_key)


if __name__ == '__main__':
    unittest.main()
