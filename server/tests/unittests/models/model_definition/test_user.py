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
        expected_attributes = ['id', 'uuid', 'email', 'password', 'confirmed', 'deleted', 'site']
        for attr in expected_attributes:
            self.assertTrue(hasattr(User, attr), f"User should have an attribute '{attr}'")

        # Test column types
        self.assertIsInstance(User.id.type, Integer)
        self.assertIsInstance(User.uuid.type, String)
        self.assertIsInstance(User.email.type, String)
        self.assertIsInstance(User.password.type, String)
        self.assertIsInstance(User.confirmed.type, Boolean)
        self.assertIsInstance(User.deleted.type, Boolean)

        # Test unique constraints
        self.assertTrue(User.uuid.unique)
        self.assertTrue(User.email.unique)

        # Test default value
        self.assertFalse(User.deleted.default.arg)

        # Test primary key
        self.assertTrue(User.id.primary_key)

        # Test relationship
        self.assertTrue(hasattr(User, 'site'))
        relationship_property = User.site.property
        self.assertEqual(relationship_property.back_populates, 'user')
        self.assertFalse(relationship_property.uselist)


if __name__ == '__main__':
    unittest.main()