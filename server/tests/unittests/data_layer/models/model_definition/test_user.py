import unittest
from sqlalchemy import Integer, String, Boolean
from sqlalchemy.orm import relationship
from data_layer.models.model_definition.user import User
from server.tests.unittests.setup_models import SetupModels


class TestUserModel(SetupModels):
    def test_user_model_definition(self):
        # Test table name
        self.assertEqual(User.__tablename__, 'user')

        # Test attribute existence
        expected_attributes = ['id', 'uuid', 'name', 'email', 'password', 'confirmed', 'deleted', 'site', 'spaces', 'pages', 'cards', 'blocks']
        for attr in expected_attributes:
            self.assertTrue(hasattr(User, attr), f"User should have an attribute '{attr}'")

        # Test column types
        self.assertIsInstance(User.id.type, Integer)
        self.assertIsInstance(User.uuid.type, String)
        self.assertIsInstance(User.name.type, String)
        self.assertIsInstance(User.email.type, String)
        self.assertIsInstance(User.password.type, String)
        self.assertIsInstance(User.confirmed.type, Boolean)
        self.assertIsInstance(User.deleted.type, Boolean)

        # Test unique constraints
        self.assertTrue(User.uuid.unique)
        self.assertTrue(User.email.unique)

        # Test default value for 'deleted'
        self.assertFalse(User.confirmed.default.arg)
        self.assertFalse(User.deleted.default.arg)

        # Test primary key
        self.assertTrue(User.id.primary_key)

        # Test relationships
        self.assertTrue(hasattr(User, 'site'))
        site_relationship = User.site.property
        self.assertEqual(site_relationship.back_populates, 'user')
        self.assertFalse(site_relationship.uselist)

        self.assertTrue(hasattr(User, 'spaces'))
        spaces_relationship = User.spaces.property
        self.assertEqual(spaces_relationship.back_populates, 'user')
        self.assertTrue(spaces_relationship.uselist)

        self.assertTrue(hasattr(User, 'pages'))
        pages_relationship = User.pages.property
        self.assertEqual(pages_relationship.back_populates, 'user')
        self.assertTrue(pages_relationship.uselist)

        self.assertTrue(hasattr(User, 'cards'))
        cards_relationship = User.cards.property
        self.assertEqual(cards_relationship.back_populates, 'user')
        self.assertTrue(cards_relationship.uselist)

        self.assertTrue(hasattr(User, 'blocks'))
        blocks_relationship = User.blocks.property
        self.assertEqual(blocks_relationship.back_populates, 'user')
        self.assertTrue(blocks_relationship.uselist)


if __name__ == '__main__':
    unittest.main()
