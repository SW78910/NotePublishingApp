import json
from typing import Optional
from unittest import TestCase, main
from datetime import datetime, timedelta, timezone
import requests

from server.tests.integration_tests.jwt_engine import decode_jwt, SecretKey, generate_test_token
from server.tests.integration_tests.routing import ApiCallsSql
from server.tests.integration_tests.urls import URLs
from server.tests.integration_tests.utils.sql_db_transaction import prime_database
from server.tests.integration_tests.test_db.test_db_engine import test_dal
from sqlalchemy.sql import text
import bcrypt
import uuid
import config
from redis import Redis


class TestSoftDelete(TestCase):
    def setUp(self) -> None:
        prime_database(route=ApiCallsSql.AUTH, sql_file="core_setup.sql")
        self.password = "test"

    def tearDown(self) -> None:
        pass

    @staticmethod
    def generate_jwt(user_id) -> str:
        return generate_test_token(user_id=user_id)

    @staticmethod
    def api_call(jwt: str) -> requests.Response:
        headers = {
            'Content-Type': 'application/json',
            'token': jwt
        }
        return requests.post(
            url=URLs().auth + '/token-refresh/post',
            headers=headers
        )

    @staticmethod
    def extract_tokens(jwt: str) -> dict:
        extracted_jwt = decode_jwt(token=jwt, secret_key=SecretKey.SECRET.value)
        return extracted_jwt

    def check_db(self, user_id: dict):
        sql_query = text('SELECT * FROM "user" WHERE id = :user_id;')
        params = {
            "user_id": user_id
        }

        with test_dal.engine.connect() as connection:
            result = connection.execute(sql_query, params)
            outcome = result.fetchone()

            column_names = [
                "id", "uuid", "name", "email", "password", "confirmed", "deleted"
            ]

            if outcome is not None:
                outcome = dict(zip(column_names, outcome))
                return outcome
            else:
                self.assertEqual(True, False, "entry not found in db")

    def test_refresh_token_success(self):
        jwt = self.generate_jwt(user_id=1)
        response = self.api_call(jwt=jwt)
        body = response.json()

        self.assertEqual(response.status_code, 201)
        extracted_token = self.extract_tokens(jwt=body["new_token"])

        self.assertEqual(extracted_token["user_id"], 1)
        self.assertNotEqual(body["new_token"], jwt)


if __name__ == '__main__':
    main()
