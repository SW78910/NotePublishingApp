import json
from typing import Optional
from unittest import TestCase, main
from datetime import datetime, timedelta, timezone
import requests

from server.tests.integration_tests.jwt_engine import generate_test_token, generate_test_token_expired
from server.tests.integration_tests.routing import ApiCallsSql
from server.tests.integration_tests.urls import URLs
from server.tests.integration_tests.utils.sql_db_transaction import prime_database


class TestGetIndividualUser(TestCase):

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
        return requests.get(
            url=URLs().auth + '/user/get',
            headers=headers
        )

    def test_get_user_success(self):
        response = TestGetIndividualUser.api_call(user_id=1)
        body = response.json()

        expected = {
            "name": "user1",
            "email": "user1@example.com"
        }

        self.assertEqual(body, expected)
        self.assertEqual(response.status_code, 200)

    def test_expired_jwt(self):
        response = TestGetIndividualUser.api_call(user_id=1, expired_jwt=True)

        self.assertEqual(response.json(), {
            "Error": "JWT Invalid"
        })
        self.assertEqual(response.status_code, 401)

    def test_get_user_not_confirmed(self):
        response = TestGetIndividualUser.api_call(user_id=2)
        body = response.json()

        self.assertEqual(response.status_code, 401)
        self.assertEqual(body, {"Error": "User not confirmed"})

    def test_get_user_already_deleted(self):
        response = TestGetIndividualUser.api_call(user_id=3)
        body = response.json()

        self.assertEqual(response.status_code, 401)
        self.assertEqual(body, {"Error": "User deleted"})

    def test_user_not_found(self):
        response = TestGetIndividualUser.api_call(user_id=5)
        body = response.json()

        self.assertEqual(response.status_code, 401)
        self.assertEqual(body, {'Error': 'User not found - No row was found when one was required'})


if __name__ == '__main__':
    main()
