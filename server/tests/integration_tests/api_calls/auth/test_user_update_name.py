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


class TestUserUpdateName(TestCase):
    def setUp(self) -> None:
        prime_database(route=ApiCallsSql.AUTH, sql_file="core_setup.sql")
        self.password = "test"

    def tearDown(self) -> None:
        pass

    @staticmethod
    def generate_jwt(user_id) -> str:
        return generate_test_token(user_id=user_id)

    @classmethod
    def api_call(cls, payload: dict, user_id: int) -> requests.Response:
        headers = {
            'Content-Type': 'application/json',
            'token': cls.generate_jwt(user_id=user_id)
        }
        return requests.post(
            url=URLs().auth + '/update/name',
            headers=headers,
            data=json.dumps(payload, indent=4)
        )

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
                self.assertEqual(outcome["name"], "Sam")
            else:
                self.assertEqual(True, False, "entry not found in db")

    def test_update_name_success(self):
        payload = {
            "new_name": "sam"
        }
        response = self.api_call(payload=payload, user_id=1)

        self.assertEqual(response.status_code, 201)
        self.assertEqual(response.json()["email"], "user1@example.com")
        self.assertEqual(response.json()["name"], "sam")
        self.check_db(user_id=1)

    def test_update_name_missing_user(self):
        payload = {
            "new_name": "sam"
        }
        response = self.api_call(payload=payload, user_id=5)

        print(response.text)
        print(response.status_code)

        # self.assertEqual(response.status_code, 201)
        # self.assertEqual(response.json()["email"], "user1@example.com")
        # self.assertEqual(response.json()["name"], "sam")
        # self.check_db(user_id=1)



