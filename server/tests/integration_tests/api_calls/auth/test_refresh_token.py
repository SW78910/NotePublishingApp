import json
from typing import Optional
from unittest import TestCase, main
from datetime import datetime, timedelta, timezone
import requests

from server.tests.integration_tests.jwt_engine import decode_jwt, SecretKey, generate_test_token, generate_test_token_expired
from server.tests.integration_tests.routing import ApiCallsSql
from server.tests.integration_tests.urls import URLs
from server.tests.integration_tests.utils.sql_db_transaction import prime_database
from server.tests.integration_tests.test_db.test_db_engine import test_dal
from sqlalchemy.sql import text


class TestRefreshToken(TestCase):
    def setUp(self) -> None:
        prime_database(route=ApiCallsSql.AUTH, sql_file="core_setup.sql")
        self.password = "test"

    def tearDown(self) -> None:
        pass

    @staticmethod
    def generate_jwt(user_id) -> str:
        return generate_test_token(user_id=user_id)

    @staticmethod
    def generate_jwt_expired(user_id) -> str:
        return generate_test_token_expired(user_id=user_id)

    @staticmethod
    def extract_tokens(body: dict) -> dict:
        extracted_jwt = decode_jwt(token=body["new_jwt"], secret_key=SecretKey.SECRET.value)
        return extracted_jwt

    @classmethod
    def api_call(cls, user_id: int, expired_jwt: bool = False) -> requests.Response:
        headers = {}
        if expired_jwt is False:
            headers = {
                'Content-Type': 'application/json',
                'token': cls.generate_jwt(user_id=user_id)
            }
        elif expired_jwt is True:
            headers = {
                'Content-Type': 'application/json',
                'token': cls.generate_jwt_expired(user_id=user_id)
            }
        return requests.post(
            url=URLs().auth + '/token-refresh/post',
            headers=headers
        )

    def test_refresh_token_success(self):
        response = self.api_call(user_id=1)
        body = response.json()

        extracted_token = self.extract_tokens(body=body)
        self.assertEqual(extracted_token["user_id"], 1)

    def test_expired_jwt(self):
        response = self.api_call(user_id=1, expired_jwt=True)

        self.assertEqual(response.json(), {
            "Error": "JWT Invalid"
        })
        self.assertEqual(response.status_code, 401)


