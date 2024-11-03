"""
This file defines the confirmation email process.
"""
import mailchimp_transactional as MailchimpTransactional
import config


class ConfirmationEmail:
    """
    This class is responsible for configuring a confirmation email and sending it.
    """

    def __init__(self, unique_id: str, name: str, recipient_email: str) -> None:
        """
        The constructor for the ConfirmationEmail class.
        """
        self.unique_id: str = unique_id
        self.name: str = name
        self.recipient_email: str = recipient_email

    def _define_confirmation_url(self) -> str:
        """
        Defines the confirmation url that the user has to visit to confirm their account.
        """
        return f"{config.FRONT_END_FULL_URL}/verify/{self.unique_id}"

    def send(self) -> None:
        """
        Sends the confirmation email to the new user.
        """
        mailchimp = MailchimpTransactional.Client(config.EMAIL_API_KEY)
        template_name = "confirm-email"

        message = {
            "to": [
                {
                    "email": self.recipient_email,
                    "type": "to"
                }
            ],
            "global_merge_vars": [
                {
                    "name": "NAME",
                    "content": self.name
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
