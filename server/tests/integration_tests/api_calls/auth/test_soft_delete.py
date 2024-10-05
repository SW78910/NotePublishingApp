import json
from unittest import TestCase, main

import requests

from routing import ApiCallsSql
from urls import AuthUrl
from utils.sql_db_transaction import prime_database
from api_calls.users.test_get_individual import TestGetIndividualUser


class TestSoftDeleteUser(TestCase):

    def setUp(self) -> None:
        prime_database(route=ApiCallsSql.USERS, sql_file="soft_delete.sql")
        self.expected_outcome = {
            'id': 3,
            'first_name': 'user3',
            'last_name': 'Beam',
            'email': 'user3@example.com',
            'confirmed': True,
            'super_admin': False,
            'admin': False,
            'blocked': False,
            'deleted': True,
            'unique_id': 'unique_id_3',
            'created_at': 'unique_id_3'
        }

    def tearDown(self) -> None:
        pass

    @staticmethod
    def api_call(payload: dict):
        return requests.post(
            url=AuthUrl().user + '/soft/delete',
            headers={'Content-Type': 'application/json'},
            data=json.dumps(payload, indent=4)  # Converts the payload to a JSON string
        )

    def test_delete_pass_email(self):
        response = self.api_call(payload={
            "email": "user3@example.com"
        })
        self.assertEqual(None, response.json())
        self.assertEqual(200, response.status_code)

        get_response = TestGetIndividualUser.api_call(payload={
            "email": "user3@example.com"
        })
        self.assertEqual(self.expected_outcome, get_response.json())

    def test_delete_pass_id(self):
        response = self.api_call(payload={
            "id": 3
        })
        self.assertEqual(None, response.json())
        self.assertEqual(200, response.status_code)

        get_response = TestGetIndividualUser.api_call(payload={
            "email": "user3@example.com"
        })
        self.assertEqual(self.expected_outcome, get_response.json())

    def test_delete_unique_id(self):
        response = self.api_call(payload={
            "unique_id": "unique_id_3"
        })
        self.assertEqual(None, response.json())
        self.assertEqual(200, response.status_code)

        get_response = TestGetIndividualUser.api_call(payload={
            "email": "user3@example.com"
        })
        self.assertEqual(self.expected_outcome, get_response.json())

    def test_delete_wrong_id(self):
        response = self.api_call(payload={
            "id": 300
        })
        self.assertEqual("user not found", response.json())
        self.assertEqual(404, response.status_code)

    def test_delete_wrong_unique_id(self):
        response = self.api_call(payload={
            "unique_id": "unique_id_300"
        })
        self.assertEqual("user not found", response.json())
        self.assertEqual(404, response.status_code)

    def test_delete_request(self):
        response = self.api_call(payload={})
        self.assertEqual(400, response.status_code)
        self.assertEqual("email, id or unique id must be provided", response.json())


if __name__ == '__main__':
    main()
