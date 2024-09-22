"""
This file defines the email process that defines the reset password for the email.
"""
import mailchimp_transactional as MailchimpTransactional
import config


class PasswordResetEmail:
    """
    This class is responsible for configuring a password reset email and sending it.

    Attributes:
        unique_id (str): the unique ID of the user getting the email
        user_name (str): the name of the user getting the email
    """

    def __init__(self, unique_id: str, user_name: str, recipient_email: str) -> None:
        """
        The constructor for the PasswordResetEmail class.

        :param unique_id: (str) the unique ID of the user getting the email
        :param user_name: (str) the name of the user getting the email
        :param recipient_email: (str) the email that the email is being sent to
        """
        self.unique_id: str = unique_id
        self.user_name: str = user_name
        self.recipient_email: str = recipient_email

    def _define_reset_url(self) -> str:
        """
        Defines the reset password url that the user has to visit to confirm their account.

        :return: (str) the URL that will confirm the user account
        """
        return f"{config.FRONT_END_FULL_URL}/password/reset/{self.unique_id}"

    def send(self) -> None:
        """
        Sends the reset email password.

        Returns: None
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
                    "name": "RESET_URL",
                    "content": self._define_reset_url(),
                },
            ]
        }
        mailchimp.messages.send_template({
            "template_name": template_name, "template_content": [{}], "message": message}
        )
