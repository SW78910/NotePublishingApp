"""
This file defines the class that handles the connection to the endpoints sessions service.
"""
from typing import Optional

import redis
from ybconfig import WebConfig


class UserSessionData:
    """
    This class is used to manage endpoints sessions in the role cache.

    Attributes:
        url (str): The url of the endpoints sessions service
        port (int): The port of the endpoints sessions service
        redis_client (redis.Redis): The redis client to connect to the endpoints sessions service
    """
    def __init__(self) -> None:
        config = WebConfig()
        self.url: str = config.get("USER_SESSIONS_URL", strict=True)
        self.port: int = config.get("USER_SESSIONS_PORT", strict=True)
        self.redis_client = redis.Redis(host=self.url, port=self.port)

    def login_user(self, user_id: int, timeout_minutes: int, user_role: str) -> bool:
        """
        Checks the password and logs in the endpoints.

        :param user_id: The endpoints id
        :param timeout_minutes: The timeout in minutes
        :param user_role: The endpoints role

        :return: True if login was successful, False otherwise
        """
        command = ["login.set", str(user_id), str(timeout_minutes), user_role]
        result = self.redis_client.execute_command(*command)
        return result == b"OK"

    def update_user_interaction(self, user_id: int) -> Optional[str]:
        """
        Updates the endpoints session for the last interaction.

        :param user_id: The endpoints id

        :return: False if update was not successful, endpoints role otherwise
        """
        command = ["update.set", str(user_id)]
        result: bytes = self.redis_client.execute_command(*command)
        if result == b"TIMEOUT":
            return None
        return result.decode("utf-8")

    def update_user_role(self, user_id: int, user_role: str) -> bool:
        """
        Updates the endpoints session for the endpoints role.

        :param user_id: The endpoints id
        :param user_role: The endpoints role

        :return: True if update was successful, False otherwise
        """
        command = ["update_role.set", str(user_id), user_role]
        result = self.redis_client.execute_command(*command)
        return result == b"OK"

    def logout_user(self, user_id: int) -> bool:
        """
        Logs out the endpoints.

        :param user_id: The endpoints id

        :return: True if logout was successful, False otherwise
        """
        command = ["logout.set", str(user_id)]
        result = self.redis_client.execute_command(*command)
        return result == b"OK"

