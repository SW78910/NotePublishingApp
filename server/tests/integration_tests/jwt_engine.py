"""
This file contains the function to decode the JWT token.
"""
from datetime import datetime, timedelta, timezone
from enum import Enum

import jwt


class SecretKey(Enum):
    SECRET = "test_secret_key"


def decode_jwt(token: str, secret_key: str):
    """
    Decodes the JWT token.

    :param token: the JWT token to be decoded
    :param secret_key: the secret key to decode the JWT token
    :return: the decoded JWT token
    """
    try:
        decoded = jwt.decode(token, secret_key, algorithms=["HS256"])
        return decoded
    except jwt.ExpiredSignatureError:
        return "Token has expired"
    except jwt.InvalidTokenError:
        return "Invalid Token"


def generate_test_token(**kwargs) -> str:
    expiry_time = datetime.now(tz=timezone.utc) + timedelta(hours=4)
    payload = {
        **kwargs,
        'expiry_time': expiry_time.timestamp()
    }
    return jwt.encode(payload, SecretKey.SECRET.value, algorithm="HS256")


def generate_test_token_expired(**kwargs) -> str:
    expiry_time = datetime.now(tz=timezone.utc) - timedelta(hours=2)
    payload = {
        **kwargs,
        'expiry_time': expiry_time.timestamp()
    }
    return jwt.encode(payload, SecretKey.SECRET.value, algorithm="HS256")
