import json
from typing import Optional
from unittest import TestCase, main
from datetime import datetime, timedelta, timezone
import requests

from server.tests.integration_tests.jwt_engine import decode_jwt, SecretKey
from server.tests.integration_tests.routing import ApiCallsSql
from server.tests.integration_tests.urls import URLs
from server.tests.integration_tests.utils.sql_db_transaction import prime_database
from server.tests.integration_tests.test_db.test_db_engine import test_dal
from sqlalchemy.sql import text


class TestLogin(TestCase):

    def setUp(self) -> None:
        prime_database(route=ApiCallsSql.AUTH, sql_file="core_setup.sql")
        self.password = "test"

    def tearDown(self) -> None:
        pass

    @staticmethod
    def api_call(payload: dict) -> requests.Response:
        return requests.get(
            url=URLs().auth + '/login/get',
            headers={'Content-Type': 'application/json'},
            data=json.dumps(payload, indent=4)
        )

    @staticmethod
    def extract_tokens(body: dict) -> dict:
        extracted_jwt = decode_jwt(token=body["jwt"], secret_key=SecretKey.SECRET.value)
        return extracted_jwt

    def check_db(self, user_id: int):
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
                self.assertEqual(outcome["deleted"], False)
            else:
                self.assertEqual(True, False, "entry not found in db")

    def test_login_success(self):
        payload = {
            "email": "user1@example.com",
            "password": self.password
        }

        response = self.api_call(
            payload=payload
        )
        body = response.json()

        self.assertEqual(200, response.status_code)
        self.assertEqual(isinstance(body["jwt"], str), True)

        # Check the JWT token
        extracted_jwt = self.extract_tokens(body=body)
        self.assertEqual(1, extracted_jwt["user_id"])

    def test_login_wrong_password(self):
        payload = {
            "email": "user1@example.com",
            "password": "wrong_password"
        }

        response = self.api_call(
            payload=payload
        )
        body = response.json()

        self.assertEqual(401, response.status_code)
        self.assertEqual(body, {'Error': 'Password Invalid'})

    def test_login_wrong_email(self):
        payload = {
            "email": "user7@example.com",
            "password": self.password
        }

        response = self.api_call(
            payload=payload
        )
        body = response.json()

        self.assertEqual(401, response.status_code)
        self.assertEqual(body, {'Error': 'User not found - No row was found when one was required'})

    def test_login_not_confirmed_user(self):
        payload = {
            "email": "user2@example.com",
            "password": self.password
        }

        response = self.api_call(
            payload=payload
        )
        body = response.json()

        self.assertEqual(body, {'Error': 'User must be confirmed to login'})
        self.assertEqual(401, response.status_code)

    def test_login_soft_deleted_user(self):
        payload = {
            "email": "user3@example.com",
            "password": self.password
        }

        response = self.api_call(
            payload=payload
        )
        body = response.json()

        self.assertEqual(200, response.status_code)
        self.assertEqual(isinstance(body["jwt"], str), True)

        extracted_jwt = self.extract_tokens(body=body)
        self.assertEqual(3, extracted_jwt["user_id"])
        self.check_db(user_id=3)


if __name__ == '__main__':
    main()
