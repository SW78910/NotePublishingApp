import unittest
from unittest.mock import patch, MagicMock
import config
from auth.emails.confirmation import ConfirmationEmail


class TestConfirmationEmail(unittest.TestCase):

    def setUp(self):
        # Setup common test data
        self.unique_id = "12345"
        self.user_name = "John Doe"
        self.recipient_email = "john.doe@example.com"
        self.email_instance = ConfirmationEmail(
            unique_id=self.unique_id,
            user_name=self.user_name,
            recipient_email=self.recipient_email,
        )

    @patch('auth.emails.confirmation.config')
    def test_define_confirmation_url(self, mock_config):
        mock_config.FRONT_END_FULL_URL = "https://example.com"
        expected_url = f"https://example.com/verify/{self.unique_id}"
        result_url = self.email_instance._define_confirmation_url()
        self.assertEqual(result_url, expected_url)

    @patch('auth.emails.confirmation.config')
    @patch('auth.emails.confirmation.MailchimpTransactional')
    def test_send_email(self, mock_mailchimp, mock_config):
        mock_client_instance = MagicMock()
        mock_mailchimp.Client.return_value = mock_client_instance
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
                        "name": "USERNAME",
                        "content": self.user_name
                    },
                    {
                        "name": "CONFIRMATION_URL",
                        "content": self.email_instance._define_confirmation_url(),
                    },
                ]
            }
        }
        mock_client_instance.messages.send_template.assert_called_once_with(expected_message)


if __name__ == '__main__':
    unittest.main()