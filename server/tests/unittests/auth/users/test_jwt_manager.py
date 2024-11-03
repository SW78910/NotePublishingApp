import unittest
from unittest.mock import patch, MagicMock
from datetime import datetime, timedelta, timezone
from jwt import ExpiredSignatureError, InvalidTokenError
from auth.users.jwt_manager import JwTManager


class TestJwTManager(unittest.TestCase):

    @patch('auth.users.jwt_manager.config.SECRET_KEY', 'test_secret_key')
    def setUp(self):
        self.test_data = {'user_id': 1, 'game_session_id': 123}
        self.jwt_manager = JwTManager(**self.test_data)

    @patch('auth.users.jwt_manager.jwt.encode', return_value='encoded_token')
    def test_encode(self, mock_jwt_encode):
        token = self.jwt_manager.encode()
        self.assertEqual(token, 'encoded_token')
        mock_jwt_encode.assert_called_once_with(
            {**self.test_data, 'expiry_time': self.jwt_manager.expiry_time},
            'test_secret_key',
            algorithm='HS256'
        )

    @patch('auth.users.jwt_manager.jwt.decode', return_value={'user_id': 1, 'game_session_id': 123})
    def test_decode_success(self, mock_jwt_decode):
        decoded_data = self.jwt_manager.decode('encoded_token')
        self.assertEqual(decoded_data, self.test_data)
        mock_jwt_decode.assert_called_once_with(
            'encoded_token',
            'test_secret_key',
            algorithms=['HS256']
        )

    @patch('auth.users.jwt_manager.jwt.decode', side_effect=InvalidTokenError('Invalid token'))
    @patch('auth.users.jwt_manager.logging.getLogger')
    def test_decode_failure(self, mock_get_logger, mock_jwt_decode):
        mock_logger = MagicMock()
        mock_get_logger.return_value = mock_logger

        decoded_data = self.jwt_manager.decode('invalid_token')
        self.assertIsNone(decoded_data)
        mock_logger.info.assert_called_once()

    def test_expiry_time(self):
        expected_expiry_time = datetime.now(tz=timezone.utc) + timedelta(hours=4)
        self.assertAlmostEqual(self.jwt_manager.expiry_time, expected_expiry_time, delta=timedelta(seconds=1))

    @patch('auth.users.jwt_manager.jwt.decode', side_effect=ExpiredSignatureError('Token has expired'))
    def test_decode_expired_token(self, mock_jwt_decode):
        decoded_data = self.jwt_manager.decode('expired_token')
        self.assertIsNone(decoded_data)


if __name__ == '__main__':
    unittest.main()