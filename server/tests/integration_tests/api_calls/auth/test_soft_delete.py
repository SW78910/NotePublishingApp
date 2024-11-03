import json
from typing import Optional
from unittest import TestCase, main
from datetime import datetime, timedelta, timezone
import requests

from server.tests.integration_tests.jwt_engine import generate_test_token, generate_test_token_expired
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
    def generate_jwt_expired(user_id) -> str:
        return generate_test_token_expired(user_id=user_id)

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
            url=URLs().auth + '/delete/soft/post',
            headers=headers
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
                self.assertEqual(outcome["deleted"], True)
            else:
                self.assertEqual(True, False, "entry not found in db")

    def test_soft_delete_success(self):
        response = TestSoftDelete.api_call(user_id=1)
        body = response.json()

        self.assertEqual(response.status_code, 201)
        self.assertEqual(body, {})
        self.check_db(user_id=1)

    def test_expired_jwt(self):
        response = TestSoftDelete.api_call(user_id=1, expired_jwt=True)
        body = response.json()

        self.assertEqual(response.json(), {
            "Error": "JWT Invalid"
        })
        self.assertEqual(response.status_code, 401)

    def test_user_not_confirmed(self):
        response = TestSoftDelete.api_call(user_id=2)
        body = response.json()

        self.assertEqual(body, {"Error": "User must be confirmed before resetting password"})
        self.assertEqual(response.status_code, 401)

    def test_user_already_deleted(self):
        response = TestSoftDelete.api_call(user_id=3)
        body = response.json()

        self.assertEqual(body, {"Error": "User already deleted"})
        self.assertEqual(response.status_code, 401)

    def test_user_not_found(self):
        response = TestSoftDelete.api_call(user_id=5)
        body = response.json()

        self.assertEqual(response.status_code, 401)
        self.assertEqual(body, {'Error': 'User not found - No row was found when one was required'})


if __name__ == '__main__':
    main()
