import json
from unittest import TestCase, main
import re

import requests

from api_calls.users.test_get_individual import TestGetIndividualUser
from routing import ApiCallsSql
from urls import AuthUrl
from utils.sql_db_transaction import prime_database


class TestRequestPasswordReset(TestCase):

    def setUp(self) -> None:
        prime_database(route=ApiCallsSql.USERS, sql_file="request_password_reset.sql")

    def tearDown(self) -> None:
        pass

    def check_confirm(self, uuid_input: str):
        response = TestGetIndividualUser.api_call(payload={
            "id": 3
        })
        self.assertEqual(200, response.status_code)
        self.assertNotEqual(uuid_input, response.json()["unique_id"])

    @staticmethod
    def api_call(payload: dict):
        return requests.post(
            url=AuthUrl().user + '/password/reset/request',
            headers={'Content-Type': 'application/json'},
            data=json.dumps(payload, indent=4)
        )

    def test_get_pass(self):
        uuid_pattern = r'^[a-f0-9]{8}-[a-f0-9]{4}-[1-5][a-f0-9]{3}-[89ab][a-f0-9]{3}-[a-f0-9]{12}$'

        response = self.api_call(payload={"id": 3})
        self.assertRegex(response.json(), uuid_pattern)
        self.assertEqual(200, response.status_code)
        self.check_confirm(uuid_input="unique_id_3")

    def test_not_confirmed(self):
        response = self.api_call(payload={"id": 1})
        self.assertEqual("User not confirmed", response.json())
        self.assertEqual(401, response.status_code)

    def test_repeated(self):
        uuid_pattern = r'^[a-f0-9]{8}-[a-f0-9]{4}-[1-5][a-f0-9]{3}-[89ab][a-f0-9]{3}-[a-f0-9]{12}$'

        _ = self.api_call(payload={"id": 3})
        response = self.api_call(payload={"id": 3})
        # the user needs to be able to request again incase they have deleted the email
        self.assertRegex(response.json(), uuid_pattern)
        self.assertEqual(200, response.status_code)
        self.check_confirm(uuid_input="unique_id_3")


if __name__ == '__main__':
    main()
