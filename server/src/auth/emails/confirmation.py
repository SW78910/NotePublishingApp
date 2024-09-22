"""
This file defines the confirmation email process.
"""
import mailchimp_transactional as MailchimpTransactional
import config


class ConfirmationEmail:
    """
    This class is responsible for configuring a confirmation email and sending it.

    Attributes:
        unique_id (Language): the unique ID of the user getting the email
        user_name (str): the name of the user getting the email
    """

    def __init__(self, unique_id: str, user_name: str, recipient_email: str) -> None:
        """
        The constructor for the ConfirmationEmail class.

        :param unique_id: (str) the unique ID of the user getting the email
        :param user_name: (str) the name of the user getting the email
        :param recipient_email: (str) the email that the email is being sent to
        """
        self.unique_id: str = unique_id
        self.user_name: str = user_name
        self.recipient_email: str = recipient_email

    def _define_confirmation_url(self) -> str:
        """
        Defines the confirmation url that the user has to visit to confirm their account.

        :return: (str) the URL that will confirm the user account
        """
        return f"{config.FRONT_END_FULL_URL}/verify/{self.unique_id}"

    def send(self) -> None:
        """
        Sends the confirmation email to the new user.

        Returns: None
        """
        mailchimp = MailchimpTransactional.Client(config.EMAIL_API_KEY)
        template_name = "confirm-email"

        url = self._define_confirmation_url()
        message = {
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
                    "content": self._define_confirmation_url(),
                },
            ]
        }
        mailchimp.messages.send_template({
            "template_name": template_name, "template_content": [{}], "message": message
        })
