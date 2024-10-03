import unittest
from unittest.mock import MagicMock, patch
from datetime import timedelta
from redis import Redis
from auth.emails.utils import request_is_limited, is_email_rate_limited, is_in_production


class TestRateLimiting(unittest.TestCase):

    @patch.object(Redis, 'get')
    @patch.object(Redis, 'decrby')
    @patch.object(Redis, 'expire')
    @patch.object(Redis, 'setnx')
    def test_request_is_limited_not_limited(self, mock_setnx, mock_expire, mock_decrby, mock_get):
        # Set up mock responses
        mock_setnx.return_value = True  # Simulate key creation in Redis
        mock_get.return_value = 5  # Simulate there are 5 requests left

        r = Redis()  # Use mock Redis client
        key = "test_email@example.com"
        limit = 10
        period = timedelta(minutes=60)

        result = request_is_limited(r, key, limit, period)

        # Check if correct Redis commands were executed
        mock_setnx.assert_called_once_with(key, limit)
        mock_expire.assert_called_once_with(key, int(period.total_seconds()))
        mock_decrby.assert_called_once_with(key, 1)

        # Check result
        self.assertFalse(result)

    @patch.object(Redis, 'get')
    @patch.object(Redis, 'decrby')
    @patch.object(Redis, 'expire')
    @patch.object(Redis, 'setnx')
    def test_request_is_limited_reached_limit(self, mock_setnx, mock_expire, mock_decrby, mock_get):
        # Set up mock responses
        mock_setnx.return_value = False  # Simulate key already exists in Redis
        mock_get.return_value = 0  # Simulate rate limit reached

        r = Redis()  # Use mock Redis client
        key = "test_email@example.com"
        limit = 10
        period = timedelta(minutes=60)

        result = request_is_limited(r, key, limit, period)

        self.assertTrue(result)
        mock_decrby.assert_not_called()
        mock_get.assert_called_once_with(key)

    @patch.object(Redis, 'get')
    @patch.object(Redis, 'setnx')
    @patch.object(Redis, 'expire')
    def test_request_is_limited_new_key_set(self, mock_expire, mock_setnx, mock_get):
        # Simulate setnx returning True (key created)
        mock_setnx.return_value = True
        mock_get.return_value = 10  # Initial value before decrement

        r = Redis()  # Use mock Redis client
        key = "test_email@example.com"
        limit = 10
        period = timedelta(minutes=60)

        result = request_is_limited(r, key, limit, period)

        # Verify setnx and expire were called
        mock_setnx.assert_called_once_with(key, limit)
        mock_expire.assert_called_once_with(key, int(period.total_seconds()))

        # Verify get called correctly
        mock_get.assert_called_with(key)  # First call check
        self.assertEqual(mock_get.call_count, 2)

        # Check result
        self.assertFalse(result)


class TestEmailRateLimiting(unittest.TestCase):

    @patch('auth.emails.utils.Redis')  # Mock Redis class
    @patch('auth.emails.utils.config.EMAIL_REDIS_URL', 'localhost')
    @patch('auth.emails.utils.config.EMAIL_REDIS_PORT', 6379)
    @patch('auth.emails.utils.config.EMAIL_RATE_LIMIT', 10)
    @patch('auth.emails.utils.request_is_limited')
    def test_is_email_rate_limited(self, mock_request_is_limited, mock_redis):
        # Mock Redis response
        mock_request_is_limited.return_value = True

        email = "test_email@example.com"
        result = is_email_rate_limited(email)

        # Verify if request_is_limited was called with correct params
        mock_request_is_limited.assert_called_once_with(r=mock_redis(), key=email, limit=10,
                                                        period=timedelta(minutes=60))

        # Check result
        self.assertTrue(result)

    @patch('auth.emails.utils.Redis')
    @patch('auth.emails.utils.config.EMAIL_REDIS_URL', 'localhost')
    @patch('auth.emails.utils.config.EMAIL_REDIS_PORT', 6379)
    @patch('auth.emails.utils.config.EMAIL_RATE_LIMIT', 10)
    @patch('auth.emails.utils.request_is_limited')
    def test_is_email_not_rate_limited(self, mock_request_is_limited, mock_redis):
        # Mock Redis response
        mock_request_is_limited.return_value = False

        email = "test_email@example.com"
        result = is_email_rate_limited(email)

        # Verify if request_is_limited was called with correct params
        mock_request_is_limited.assert_called_once_with(r=mock_redis(), key=email, limit=10,
                                                        period=timedelta(minutes=60))

        # Check result
        self.assertFalse(result)


class TestProductionCheck(unittest.TestCase):

    @patch('auth.emails.utils.config.PRODUCTION', 'TRUE')
    def test_is_in_production_true(self):
        result = is_in_production()
        self.assertTrue(result)

    @patch('auth.emails.utils.config.PRODUCTION', 'FALSE')
    def test_is_in_production_false(self):
        result = is_in_production()
        self.assertFalse(result)

    @patch('auth.emails.utils.config.PRODUCTION', None)
    def test_is_in_production_none(self):
        result = is_in_production()
        self.assertFalse(result)


if __name__ == '__main__':
    unittest.main()
