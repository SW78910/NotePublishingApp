import unittest
from unittest.mock import patch, MagicMock
import config
from auth.emails.password_reset import PasswordResetEmail


class TestPasswordResetEmail(unittest.TestCase):

    def setUp(self):
        # Setup common test data
        self.unique_id = "12345"
        self.user_name = "John Doe"
        self.recipient_email = "john.doe@example.com"
        self.email_instance = PasswordResetEmail(
            unique_id=self.unique_id,
            user_name=self.user_name,
            recipient_email=self.recipient_email
        )

    @patch('auth.emails.password_reset.config')
    def test_define_reset_url(self, mock_config):
        # Mock the config value for FRONT_END_FULL_URL
        mock_config.FRONT_END_FULL_URL = "https://example.com"

        # Test the _define_reset_url method
        expected_url = f"https://example.com/password/reset/{self.unique_id}"
        result_url = self.email_instance._define_reset_url()
        self.assertEqual(result_url, expected_url)

    @patch('auth.emails.password_reset.config')
    @patch('auth.emails.password_reset.MailchimpTransactional')
    def test_send_email(self, mock_mailchimp, mock_config):
        # Mock the mailchimp client instance
        mock_client_instance = MagicMock()
        mock_mailchimp.Client.return_value = mock_client_instance

        # Mock the config values for EMAIL_API_KEY
        mock_config.EMAIL_API_KEY = "test_api_key"

        # Call the send method
        self.email_instance.send()

        # Assertions
        mock_mailchimp.Client.assert_called_once_with('test_api_key')
        mock_client_instance.messages.send_template.assert_called_once()

        # Check the message passed to send_template
        expected_message = {
            "template_name": "confirm-email",
            "template_content": [{}],
            "message": {
                "to": [
                    {
                        "email": self.recipient_email,
                        "type": "to"
                    }
                ],
                "global_merge_vars": [
                    {
                        "name": "RESET_URL",
                        "content": self.email_instance._define_reset_url(),
                    },
                ]
            }
        }
        mock_client_instance.messages.send_template.assert_called_once_with(expected_message)


if __name__ == '__main__':
    unittest.main()