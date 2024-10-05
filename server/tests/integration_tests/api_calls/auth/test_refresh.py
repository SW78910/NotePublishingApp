import json
from datetime import datetime
from unittest import TestCase, main

import requests

from api_calls.auth.test_login import TestLogin
from api_calls.auth.test_session import TestGetSession
from jwt_engine import decode_jwt, SecretKey
from routing import ApiCallsSql
from urls import AuthUrl
from utils.sql_db_transaction import prime_database


class TestRefresh(TestCase):

    def setUp(self) -> None:
        prime_database(route=ApiCallsSql.AUTH, sql_file="refresh.sql")
        self.password = "test"

    def tearDown(self) -> None:
        pass

    @staticmethod
    def api_call(payload: dict) -> requests.Response:
        return requests.get(
            url=AuthUrl().auth + '/refresh',
            headers={'Content-Type': 'application/json'},
            data=json.dumps(payload, indent=4)
        )

    @staticmethod
    def extract_tokens(body: dict) -> tuple:
        extracted_jwt = decode_jwt(token=body["jwt"], secret_key=SecretKey.SECRET.value)
        extracted_refresh_token = decode_jwt(token=body["refresh_token"], secret_key=SecretKey.REFRESH_SECRET.value)
        return extracted_jwt, extracted_refresh_token

    def test_refresh_success(self):
        # login
        login_response = TestLogin.api_call(
            email="user1@example.com",
            password="test",
            payload={
                "role_id": 1
            }
        )
        self.assertEqual(200, login_response.status_code)

        login_body = login_response.json()
        login_date_created = datetime.fromisoformat(login_body["user_session"]["date_created"])
        login_token_expires = datetime.fromisoformat(login_body["user_session"]["token_expires"])
        login_refresh_token_expires = datetime.fromisoformat(login_body["user_session"]["refresh_token_expires"])

        # refresh the session with the refresh token from the login
        refresh_response = self.api_call(
            payload={
                "refresh_token": login_response.json()["refresh_token"]
            }
        )
        # chain another refresh with the refresh token from the previous refresh
        # if there is an error with the refresh token, the refresh will fail
        refresh_response = self.api_call(
            payload={
                "refresh_token": refresh_response.json()["refresh_token"]
            }
        )

        self.assertEqual(200, refresh_response.status_code)

        body = refresh_response.json()
        refresh_date_created = datetime.fromisoformat(body["user_session"]["date_created"])
        refresh_token_expires = datetime.fromisoformat(body["user_session"]["token_expires"])
        refresh_refresh_token_expires = datetime.fromisoformat(body["user_session"]["refresh_token_expires"])

        # assert that the expiration dates after the refresh are greater than the expiration dates before the refresh
        self.assertTrue(login_token_expires < refresh_token_expires)
        self.assertTrue(login_refresh_token_expires < refresh_refresh_token_expires)
        self.assertTrue(login_date_created < refresh_date_created)

        # Get the user sessions from the database
        session_response = TestGetSession.api_call(payload={"id": 1})
        session_body = session_response.json()
        self.assertEqual(200, session_response.status_code)

        # check the jwt and refresh token from the refresh to see if it matches with the session in the database
        login_extracted_jwt, login_extracted_refresh_token = TestLogin.extract_tokens(body=login_response.json())
        refresh_extracted_jwt, refresh_extracted_refresh_token = self.extract_tokens(body=refresh_response.json())

        self.assertNotEqual(login_extracted_jwt["unique_id"], session_body["token_id"])
        self.assertNotEqual(login_extracted_jwt["unique_id"], refresh_extracted_jwt["unique_id"])
        self.assertEqual(refresh_extracted_jwt["unique_id"], session_body["token_id"])

        self.assertNotEqual(login_extracted_refresh_token["unique_id"], session_body["refresh_token_id"])
        self.assertNotEqual(login_extracted_refresh_token["unique_id"], refresh_extracted_refresh_token["unique_id"])
        self.assertEqual(refresh_extracted_refresh_token["unique_id"], session_body["refresh_token_id"])


if __name__ == '__main__':
    main()
