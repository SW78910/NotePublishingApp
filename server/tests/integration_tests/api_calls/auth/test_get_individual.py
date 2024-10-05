import json
from unittest import TestCase, main

import requests

from routing import ApiCallsSql
from urls import AuthUrl
from utils.sql_db_transaction import prime_database


class TestGetIndividualUser(TestCase):

    def setUp(self) -> None:
        prime_database(route=ApiCallsSql.USERS, sql_file="get_individual_user.sql")
        self.expected_outcome = {
            'id': 3,
            'first_name': 'user3',
            'last_name': 'Beam',
            'email': 'user3@example.com',
            'confirmed': True,
            'super_admin': False,
            'admin': False,
            'blocked': False,
            'deleted': False,
            'unique_id': 'unique_id_3',
            'created_at': 'unique_id_3'
        }

    def tearDown(self) -> None:
        pass

    @staticmethod
    def api_call(payload: dict):
        return requests.get(
            url=AuthUrl().user + '/get/individual',
            headers={'Content-Type': 'application/json'},
            data=json.dumps(payload, indent=4)  # Converts the payload to a JSON string
        )

    def test_get_email(self):
        response = self.api_call(payload={
            "email": "user3@example.com"
        })
        self.assertEqual(self.expected_outcome, response.json())
        self.assertEqual(200, response.status_code)

    def test_get_wrong_email(self):
        response = self.api_call(payload={
            "email": "should_fail@example.com"
        })
        self.assertEqual("user not found", response.json())
        self.assertEqual(404, response.status_code)

    def test_get_id(self):
        response = self.api_call(payload={
            "id": 3
        })
        self.assertEqual(self.expected_outcome, response.json())
        self.assertEqual(200, response.status_code)

    def test_get_wrong_id(self):
        response = self.api_call(payload={
            "id": 300
        })
        self.assertEqual("user not found", response.json())
        self.assertEqual(404, response.status_code)

    def test_get_unique_id(self):
        response = self.api_call(payload={
            "unique_id": "unique_id_3"
        })
        self.assertEqual(self.expected_outcome, response.json())
        self.assertEqual(200, response.status_code)

    def test_get_wrong_unique_id(self):
        response = self.api_call(payload={
            "unique_id": "unique_id_300"
        })
        self.assertEqual("user not found", response.json())
        self.assertEqual(404, response.status_code)

    def test_bad_request(self):
        response = self.api_call(payload={})
        self.assertEqual(400, response.status_code)
        self.assertEqual("email, id or unique id must be provided", response.json())


if __name__ == '__main__':
    main()
