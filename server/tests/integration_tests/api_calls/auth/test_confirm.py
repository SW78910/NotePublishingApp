from unittest import TestCase, main

import requests

from api_calls.users.test_get_individual import TestGetIndividualUser
from routing import ApiCallsSql
from urls import AuthUrl
from utils.sql_db_transaction import prime_database


class TestConfirmIndividualUser(TestCase):

    def setUp(self) -> None:
        prime_database(route=ApiCallsSql.USERS, sql_file="confirm.sql")

    def tearDown(self) -> None:
        pass

    def check_confirm(self, confirm: bool):
        response = TestGetIndividualUser.api_call(payload={
            "id": 1
        })
        self.assertEqual(200, response.status_code)
        self.assertEqual(confirm, response.json()["confirmed"])

    @staticmethod
    def api_call(unique_id: str):
        return requests.get(
            url=AuthUrl().user + f'/confirm/{unique_id}',
            headers={'Content-Type': 'application/json'}
        )

    def test_get_pass(self):
        response = self.api_call(unique_id="unique_id_1")
        self.assertEqual(1, response.json())
        self.assertEqual(200, response.status_code)
        self.check_confirm(confirm=True)

    def test_not_found(self):
        response = self.api_call(unique_id="unique_id_100")
        self.assertEqual("user not found", response.json())
        self.assertEqual(404, response.status_code)
        self.check_confirm(confirm=False)

    def test_conflict(self):
        _ = self.api_call(unique_id="unique_id_1")
        self.check_confirm(confirm=True)
        response = self.api_call(unique_id="unique_id_1")
        # This is because the unique ID has changed and can no longer be found
        self.assertEqual("user not found", response.json())
        self.assertEqual(404, response.status_code)


if __name__ == '__main__':
    main()
