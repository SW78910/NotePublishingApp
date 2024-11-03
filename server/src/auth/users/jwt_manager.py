import logging
from typing import Any, Dict, Optional
import jwt
import config
from datetime import datetime, timedelta, timezone


class JwTManager:
    """
    This class is responsible for managing the encoding and decoding of JWT tokens.
    """

    ALGORITHMS = ["HS256"]

    def __init__(self, **kwargs) -> None:
        """
        The constructor for the JwTManager. Current time ends up being the expiry time of the JWT, meaning
        JWTs last for 4h.
        """
        self._secret_key: str = config.SECRET_KEY
        self.body: Dict[str, Any] = kwargs
        self.current_time = datetime.now(tz=timezone.utc) + timedelta(hours=4)

    def decode(self, encoded_token: str) -> Optional[Dict[str, Any]]:
        """
        Decodes a token to get the hidden data. We check whether the current time is past the expiry time or not.
        """
        try:
            data: dict = jwt.decode(
                encoded_token, config.SECRET_KEY, algorithms=self.ALGORITHMS
            )
            expiry_time = datetime.fromtimestamp(data["expiry_time"], tz=timezone.utc)
            if datetime.now(tz=timezone.utc) > expiry_time:
                return None  # Token is expired

            return data  # Token is valid

        except Exception as e:
            logger = logging.getLogger(__file__)
            logger.info(e)
            return None

    def encode(self) -> str:
        """
        Encodes the token for further use.
        """
        self.body['expiry_time'] = self.current_time.timestamp()
        return jwt.encode(
            self.body, config.SECRET_KEY, algorithm=self.ALGORITHMS[0]
        )
