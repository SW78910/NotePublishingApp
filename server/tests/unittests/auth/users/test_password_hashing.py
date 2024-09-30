import unittest
from unittest.mock import patch
from auth.users.password_hashing import hash_password  # Replace 'your_module' with the actual module name


class TestHashPassword(unittest.TestCase):

    @patch('auth.users.password_hashing.bcrypt.gensalt')
    @patch('auth.users.password_hashing.bcrypt.hashpw')
    def test_hash_password_success(self, mock_hashpw, mock_gensalt):
        # Setup mock return values
        mock_salt = b'$2b$12$shortsaltstring'
        mock_gensalt.return_value = mock_salt
        mock_hashed_bytes = b'$2b$12$shortsaltstringhashedpassword'
        mock_hashpw.return_value = mock_hashed_bytes

        # Call the function with a test password
        plain_password = 'testpassword'
        hashed_password = hash_password(plain_password)

        # Check that gensalt and hashpw were called with correct parameters
        mock_gensalt.assert_called_once()
        mock_hashpw.assert_called_once_with(plain_password.encode('utf-8'), mock_salt)

        # Verify the returned hashed password
        self.assertEqual(hashed_password, mock_hashed_bytes.decode('utf-8'))

    @patch('auth.users.password_hashing.bcrypt.gensalt', side_effect=Exception('Salt generation error'))
    def test_hash_password_salt_generation_failure(self, mock_gensalt):
        # Expect the function to raise an exception when salt generation fails
        with self.assertRaises(Exception) as context:
            hash_password('testpassword')

        # Check that the exception message is correct
        self.assertEqual(str(context.exception), 'Salt generation error')

    @patch('auth.users.password_hashing.bcrypt.hashpw', side_effect=Exception('Hashing error'))
    @patch('auth.users.password_hashing.bcrypt.gensalt', return_value=b'$2b$12$shortsalt')
    def test_hash_password_hashing_failure(self, mock_gensalt, mock_hashpw):
        # Expect the function to raise an exception when hashing fails
        with self.assertRaises(Exception) as context:
            hash_password('testpassword')

        # Check that the exception message is correct
        self.assertEqual(str(context.exception), 'Hashing error')


if __name__ == '__main__':
    unittest.main()