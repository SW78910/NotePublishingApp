"""
This file defines the email process that defines the reset password for the email.
"""
import mailchimp_transactional as MailchimpTransactional
import config


class PasswordResetEmail:
    """
    This class is responsible for configuring a password reset email and sending it.
    """

    def __init__(self, unique_id: str, name: str, recipient_email: str) -> None:
        """
        The constructor for the PasswordResetEmail class.
        """
        self.unique_id: str = unique_id
        self.name: str = name
        self.recipient_email: str = recipient_email

    def _define_reset_url(self) -> str:
        """
        Defines the reset password url that the user has to visit to confirm their account.
        """
        return f"{config.FRONT_END_FULL_URL}/password/reset/{self.unique_id}"

    def send(self) -> None:
        """
        Sends the reset email password.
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
                    "content": self._define_reset_url(),
                },
            ]
        }
        mailchimp.messages.send_template({
            "template_name": template_name, "template_content": [{}], "message": message}
        )
