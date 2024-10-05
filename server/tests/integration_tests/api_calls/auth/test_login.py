import json
from typing import Optional
from unittest import TestCase, main
from datetime import datetime, timedelta, timezone
import requests

from server.tests.integration_tests.jwt_engine import decode_jwt, SecretKey
from server.tests.integration_tests.routing import ApiCallsSql
from server.tests.integration_tests.urls import URLs
from server.tests.integration_tests.utils.sql_db_transaction import prime_database


class TestLogin(TestCase):

    def setUp(self) -> None:
        prime_database(route=ApiCallsSql.AUTH, sql_file="login.sql")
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
    def extract_tokens(body: dict) -> tuple:
        extracted_jwt = decode_jwt(token=body["jwt"], secret_key=SecretKey.SECRET.value)
        return extracted_jwt

    def test_login_success(self):
        payload = {
            "email": "user1@example.com",
            "password": self.password
        }

        response = self.api_call(
            payload=payload
        )
        body = response.json()
        print(body)

        self.assertEqual(200, response.status_code)
        self.assertEqual(isinstance(body["jwt"], str), True)

        # Check the JWT token
        extracted_jwt = self.extract_tokens(body=body)
        self.assertEqual(1, extracted_jwt["user_id"])
        expected_expiry_time = datetime.now(tz=timezone.utc) + timedelta(hours=4)
        self.assertEqual(expected_expiry_time.timestamp(), extracted_jwt["expiry_time"])



    def test_login_success_with_multiple_roles(self):
        response = self.api_call(
            email="user1@example.com",
            password=self.password,
            payload={}
        )
        body = response.json()

        self.assertEqual(200, response.status_code)
        self.assertEqual(isinstance(body["jwt"], str), True)
        self.assertEqual(isinstance(body["refresh_token"], str), True)

        # Check the JWT token
        extracted_jwt, extracted_refresh_token = self.extract_tokens(body=body)
        self.assertEqual(1, extracted_jwt["user_id"])
        self.assertEqual(None, extracted_jwt["role"])

        # Check the user session does not have a role or entity associated with it
        user_session = body["user_session"]
        self.assertEqual(1, user_session["user_id"])
        self.assertEqual(1, user_session["id"])
        self.assertEqual(False, user_session["logged_out"])
        self.assertEqual(None, user_session["role"])
        self.assertEqual(None, user_session["entity_id"])
        self.assertEqual(None, user_session["entity_type"])

        # assert that the possible roles are returned
        roles = body["roles"]
        self.assertEqual(1, len(roles["department_roles"]))
        self.assertEqual(2, len(roles["institution_roles"]))

        # Check that the token ids match in the tokens and the session in the database
        self.assertEqual(extracted_jwt["unique_id"], user_session["token_id"])
        self.assertEqual(extracted_refresh_token["unique_id"], user_session["refresh_token_id"])

    def test_login_false_password(self):
        response = self.api_call(
            email="user1@example.com",
            password="wrong",
            payload={}
        )
        self.assertEqual("Invalid username or password", response.json())
        self.assertEqual(401, response.status_code)
        response = TestGetSession.api_call(payload={"id": 1})
        self.assertEqual(404, response.status_code)

    def test_login_false_email(self):
        response = self.api_call(
            email="wrong",
            password=self.password,
            payload={}
        )
        self.assertEqual("Invalid username or password", response.json())
        self.assertEqual(401, response.status_code)
        response = TestGetSession.api_call(payload={"id": 1})
        self.assertEqual(404, response.status_code)

    def test_login_not_confirmed_user(self):
        response = self.api_call(
            email="user3@example.com",
            password=self.password,
            payload={}
        )
        self.assertEqual("User not confirmed", response.json())
        self.assertEqual(401, response.status_code)
        response = TestGetSession.api_call(payload={"id": 3})
        self.assertEqual(404, response.status_code)

    def test_login_blocked_user(self):
        response = self.api_call(
            email="user4@example.com",
            password=self.password,
            payload={}
        )
        self.assertEqual("User blocked", response.json())
        self.assertEqual(401, response.status_code)
        response = TestGetSession.api_call(payload={"id": 4})
        self.assertEqual(404, response.status_code)

    def test_login_no_credentials(self):
        response = self.api_call(
            payload={}
        )
        self.assertEqual("No Authorization header found", response.json())
        self.assertEqual(401, response.status_code)

    def test_login_role_no_roles_assigned_to_user(self):
        response = self.api_call(
            email="user5@example.com",
            password=self.password,
            payload={}
        )
        body = response.json()

        self.assertEqual(200, response.status_code)
        self.assertEqual(isinstance(body["jwt"], str), True)
        self.assertEqual(isinstance(body["refresh_token"], str), True)

        # Check the JWT token
        extracted_jwt, extracted_refresh_token = self.extract_tokens(body=body)
        self.assertEqual(5, extracted_jwt["user_id"])
        self.assertEqual(None, extracted_jwt["role"])

        # Check the user session does not have a role or entity associated with it
        user_session = body["user_session"]
        self.assertEqual(5, user_session["user_id"])
        self.assertEqual(1, user_session["id"])
        self.assertEqual(False, user_session["logged_out"])
        self.assertEqual(None, user_session["role"])
        self.assertEqual(None, user_session["entity_id"])
        self.assertEqual(None, user_session["entity_type"])

        # assert that the possible roles are returned
        roles = body["roles"]
        self.assertEqual(0, len(roles["department_roles"]))
        self.assertEqual(0, len(roles["institution_roles"]))

        # Check that the token ids match in the tokens and the session in the database
        self.assertEqual(extracted_jwt["unique_id"], user_session["token_id"])
        self.assertEqual(extracted_refresh_token["unique_id"], user_session["refresh_token_id"])


if __name__ == '__main__':
    main()
