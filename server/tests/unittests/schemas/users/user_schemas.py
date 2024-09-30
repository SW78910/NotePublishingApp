import unittest
from pydantic import ValidationError, BaseModel, ConfigDict
import bcrypt
from data_layer.schemas.users.user_schemas import UserCreate, UserRead, UserUpdate


class TestUserCreate(unittest.TestCase):

    def test_create_user_success(self):
        # Valid UserCreate instance
        user = UserCreate(
            email="user@example.com",
            name="sam",
            password="password123",
        )
        self.assertEqual(user.email, "user@example.com")
        self.assertEqual(user.confirmed, False)
        self.assertEqual(user.deleted, False)

        uuid4_pattern = r'^[0-9a-f]{8}-[0-9a-f]{4}-4[0-9a-f]{3}-[89ab][0-9a-f]{3}-[0-9a-f]{12}$'
        self.assertRegex(user.uuid, uuid4_pattern)

    def test_create_user_extra_field_error(self):
        # Trying to create a UserCreate with an extra field should raise a ValidationError
        with self.assertRaises(ValidationError):
            UserCreate(
                email="user@example.com",
                name="sam",
                password="password123",
                confirmed=True,
                deleted=False,
                extra_field="extra"  # This field is not allowed
            )

    def test_create_user_invalid_email_error(self):
        # Trying to create a UserCreate with an extra field should raise a ValidationError
        with self.assertRaises(ValidationError):
            UserCreate(
                email="user-example.com",
                name="sam",
                password="password123",
                confirmed=True,
                deleted=False,
            )


class TestUserRead(unittest.TestCase):

    def setUp(self):
        self.user_data_with_password = {
            "id": 1,
            "name": "sam",
            "uuid": "123e4567-e89b-12d3-a456-426614174000",
            "email": "user@example.com",
            "confirmed": True,
            "deleted": False,
            "password": bcrypt.hashpw("password123".encode('utf-8'), bcrypt.gensalt()).decode('utf-8')
        }

    def test_user_read_value(self):
        user_read = UserRead(**self.user_data_with_password)
        self.assertEqual(user_read.name, "sam")
        self.assertEqual(user_read.confirmed, True)

    def test_moderate_password_exclude_password_no_context(self):
        # Test with context to exclude the password field
        user = UserRead.model_validate(self.user_data_with_password)
        self.assertIsNone(user.password)

    def test_verify_password_success(self):
        user = UserRead.model_validate(self.user_data_with_password, context={"include_password": True})
        self.assertTrue(user.verify_password("password123"))

    def test_verify_password_failure(self):
        # Verify password with incorrect password
        user = UserRead.model_validate(self.user_data_with_password, context={"include_password": True})
        self.assertFalse(user.verify_password("wrongpassword"))

    def test_verify_password_without_password_field(self):
        # Raise error when password field is missing
        user_data_without_password = {k: v for k, v in self.user_data_with_password.items() if k != 'password'}
        user = UserRead.model_validate(user_data_without_password)
        self.assertEqual(user.id, 1)


class TestUserUpdate(unittest.TestCase):

    def test_update_user_success(self):
        # Valid UserUpdate instance with at least one updatable field
        user_update = UserUpdate(user_id=1, uuid="123e4567-e89b-12d3-a456-426614174000", password="new_password")
        self.assertEqual(user_update.user_id, 1)
        self.assertEqual(user_update.uuid, "123e4567-e89b-12d3-a456-426614174000")

    def test_update_user_all_fields_none_error(self):
        # UserUpdate with all fields except user_id as None should raise a ValidationError
        with self.assertRaises(ValidationError):
            UserUpdate(user_id=1)


if __name__ == '__main__':
    unittest.main()
