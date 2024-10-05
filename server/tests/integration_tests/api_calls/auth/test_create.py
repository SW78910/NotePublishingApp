import json
from unittest import TestCase, main

import requests

from routing import ApiCallsSql
from urls import AuthUrl
from utils.sql_db_transaction import prime_database


class TestCreateReadTeamAccess(TestCase):

    def setUp(self) -> None:
        prime_database(route=ApiCallsSql.USERS, sql_file="create.sql")

    def tearDown(self) -> None:
        pass

    @staticmethod
    def api_call(payload: dict):
        return requests.post(
            url=AuthUrl().user + '/create',
            headers={'Content-Type': 'application/json'},
            data=json.dumps(payload, indent=4)  # Converts the payload to a JSON string
        )

    def compare_response(self, email: str, body: dict, admin: bool):
        self.assertEqual(5, body["id"])
        self.assertEqual("first", body["first_name"])
        self.assertEqual("last", body["last_name"])
        self.assertEqual(email, body["email"])
        self.assertEqual(False, body["confirmed"])
        self.assertEqual(False, body["super_admin"])
        self.assertEqual(admin, body["admin"])
        self.assertEqual(False, body["blocked"])
        self.assertEqual(False, body["deleted"])

    def test_same_email(self):
        response = self.api_call(payload={
            "email": "user3@example.com",
            "password": "test"
        })
        self.assertEqual(409, response.status_code)
        self.assertEqual("email already exists", response.json())

    def test_org_email(self):
        response = self.api_call(payload={
            "email": "user3@yellowbirdconsulting.co.uk",
            "password": "test"
        })
        body = response.json()
        self.assertEqual(201, response.status_code)
        self.assertEqual(5, body["id"])
        self.assertEqual("", body["first_name"])
        self.assertEqual("", body["last_name"])
        self.assertEqual("user3@yellowbirdconsulting.co.uk", body["email"])
        self.assertEqual(False, body["confirmed"])
        self.assertEqual(True, body["super_admin"])
        self.assertEqual(True, body["admin"])
        self.assertEqual(False, body["blocked"])
        self.assertEqual(False, body["deleted"])

    def test_create_standard_user(self):
        email = "user10@example.com"
        response = self.api_call(payload={
            "email": email,
            "password": "test",
            "first_name": "first",
            "last_name": "last"
        })
        body = response.json()
        self.assertEqual(201, response.status_code)
        self.compare_response(email=email, body=body, admin=False)

    def test_just_admin(self):
        email = "user10@yellowbird.com"
        response = self.api_call(payload={
            "email": email,
            "password": "test",
            "first_name": "first",
            "last_name": "last"
        })
        body = response.json()
        self.assertEqual(201, response.status_code)
        self.compare_response(email=email, body=body, admin=True)

    def test_app_check(self):
        requests.get(
            url=AuthUrl().base + "/app/get",
            headers={'Content-Type': 'application/json'},
            # data=json.dumps(payload, indent=4)  # Converts the payload to a JSON string
        )


if __name__ == '__main__':
    main()
