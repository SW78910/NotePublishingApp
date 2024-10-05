"""
This file contains the function to decode the JWT token.
"""
import datetime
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


# def encode_refresh_token(user_id: int):
#     """
#     Encodes the refresh token.
#
#     :param user_id: the user id to be encoded
#     :return: the encoded refresh token
#     """
#     expire_time = datetime.datetime.utcnow() + datetime.timedelta(hours=4)
#
#     payload = {
#         'user_id': user_id,
#         'exp': expire_time
#     }
#     token = jwt.encode(payload, SecretKey.SECRET.value, algorithm="HS256")
#     return token
