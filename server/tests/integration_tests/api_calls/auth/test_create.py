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
import bcrypt
import uuid
import config
from redis import Redis


class TestCreate(TestCase):

    def setUp(self) -> None:
        prime_database(route=ApiCallsSql.AUTH, sql_file="core_setup.sql")
        self.password = "test"
        self.redis_client = Redis(host="0.0.0.0", port=6379, db=0)  # Hard coded redis db connection config
        self.redis_client.flushdb()

    def tearDown(self) -> None:
        self.redis_client.flushdb()

    @staticmethod
    def api_call(payload: dict) -> requests.Response:
        return requests.post(
            url=URLs().auth + '/create/post',
            headers={'Content-Type': 'application/json'},
            data=json.dumps(payload, indent=4)
        )

    @staticmethod
    def extract_tokens(body: dict) -> tuple:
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
                return outcome
            else:
                self.assertEqual(True, False, "entry not found in db")

    def test_create_success(self):
        payload = {
            "name": "user4",
            "email": "user4@example.com",
            "password": "test_password"
        }
        response = self.api_call(payload=payload)
        body = response.json()

        if config.PRODUCTION == "FALSE":
            self.assertEqual(response.status_code, 200)
            self.assertEqual(body, {"Info": "Not rate limited"})

        new_user = self.check_db(user_id=4)
        self.assertEqual(new_user["confirmed"], False)
        self.assertEqual(new_user["deleted"], False)
        self.assertEqual(new_user["id"], 4)

        is_password_correct = bcrypt.checkpw(payload["password"].encode('utf-8'), new_user["password"].encode('utf-8'))
        self.assertTrue(is_password_correct, "The password does not match the hashed value in the database")
        self.assertTrue(uuid.UUID(new_user["uuid"]).version == 4, "UUID is not of version 4")

    def test_email_rate_limit(self):
        payload = {
            "name": "user5",
            "email": "user5@example.com",
            "password": "secure_password"
        }

        # Make calls up to the limit
        for i in range(int(config.EMAIL_RATE_LIMIT)):
            prime_database(route=ApiCallsSql.AUTH, sql_file="core_setup.sql")
            response = self.api_call(payload)
            self.assertEqual(response.status_code, 200, f"Expected 200 Created, got {response.status_code} - {response.text}")

        # Additional call should hit the rate limit
        prime_database(route=ApiCallsSql.AUTH, sql_file="core_setup.sql")
        response = self.api_call(payload)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), {})

    def test_create_user_already_present(self):
        payload = {
            "name": "user3",
            "email": "user3@example.com",
            "password": "test_password"
        }
        response = self.api_call(payload=payload)
        body = response.json()

        self.assertEqual(response.status_code, 500)
        self.assertEqual(body, {"Error": "User with this email already exists."})


if __name__ == '__main__':
    main()
