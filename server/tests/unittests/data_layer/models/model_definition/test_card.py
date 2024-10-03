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

        # Test foreign key
        self.assertIsInstance(Card.user_id.foreign_keys, set)
        foreign_key = next(iter(Card.user_id.foreign_keys))
        self.assertEqual(foreign_key.column.table.name, 'user')
        self.assertEqual(foreign_key.column.name, 'id')

        # Test relationship
        self.assertTrue(hasattr(Card.user, 'property'))
        relationship_args = Card.user.property
        self.assertEqual(relationship_args.back_populates, 'cards')
        self.assertTrue(relationship_args.single_parent)

        # Collect indexes and check their existence
        indexes = {index.name: index for index in Card.__table__.indexes}

        self.assertIn('ix_card_uuid', indexes)
        self.assertIn('ix_card_user_id', indexes)

        # Check the index columns directly
        self.assertEqual(indexes['ix_card_uuid'].columns.keys(), ['uuid'])
        self.assertEqual(indexes['ix_card_user_id'].columns.keys(), ['user_id'])


if __name__ == '__main__':
    unittest.main()
