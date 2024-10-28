import json
from unittest import TestCase, main
import requests

from server.tests.integration_tests.jwt_engine import decode_jwt, SecretKey, generate_test_token
from server.tests.integration_tests.routing import ApiCallsSql
from server.tests.integration_tests.urls import URLs
from server.tests.integration_tests.utils.sql_db_transaction import prime_database


class TestGetRecursive(TestCase):

    def setUp(self) -> None:
        prime_database(route=ApiCallsSql.COMPONENTS, sql_file="get.sql")
        self.password = "test"

    @staticmethod
    def generate_jwt(user_id) -> str:
        return generate_test_token(user_id=user_id)

    @classmethod
    def api_call(cls, user_id: int, payload: dict) -> requests.Response:
        headers = {
            'Content-Type': 'application/json',
            'token': cls.generate_jwt(user_id=user_id)
        }
        return requests.get(
            url=URLs().components + '/recursive/get',
            headers=headers,
            data=json.dumps(payload, indent=4)
        )

    def test_get_recursive_success(self):
        # Get the user id from the token
        payload = {
            "start_point": "site",
            "uuid": "site_uuid_1",
            "type": "get_recursive"
        }

        response = self.api_call(user_id=1, payload=payload)
        print(response.text)

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), recursive_get_site_1)

    def test_get_recursive_success_break_point(self):
        # Get the user id from the token
        payload = {
            "start_point": "site",
            "uuid": "site_uuid_1",
            "type": "get_recursive",
            "break_point": "page"
        }

        response = self.api_call(user_id=1, payload=payload)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), recursive_get_site_1_page_break_point)

    def test_wrong_user(self):
        payload = {
            "start_point": "site",
            "uuid": "site_uuid_1",
            "type": "get_recursive"
        }

        response = self.api_call(user_id=3, payload=payload)
        self.assertEqual(response.status_code, 500)
        self.assertEqual(response.json(), {
            "Error": "Internal Server Error",
            "Message": "No row was found when one was required"
        })

    def test_wrong_uuid(self):
        payload = {
            "start_point": "page",
            "uuid": "site_uuid_6",
            "type": "get_recursive"
        }

        response = self.api_call(user_id=1, payload=payload)
        self.assertEqual(response.status_code, 500)
        self.assertEqual(response.json(), {
            "Error": "Internal Server Error",
            "Message": "No row was found when one was required"
        })

    def test_wrong_table(self):
        payload = {
            "start_point": "pagesss",
            "uuid": "page_uuid_1",
            "type": "get_recursive"
        }

        response = self.api_call(user_id=1, payload=payload)
        self.assertEqual(response.status_code, 500)
        self.assertEqual(response.json(), {
            "Message": "'pagesss' is not a valid table type.",
            "error": "Bad Request"
        })

    def test_wrong_type(self):
        payload = {
            "start_point": "page",
            "uuid": "page_uuid_1",
            "type": "get_recursiveee"
        }

        response = self.api_call(user_id=1, payload=payload)
        self.assertEqual(response.status_code, 404)
        expected = {"Error": "Error parsing operation"}
        self.assertEqual(response.json(), expected)

    def test_wrong_break_point(self):
        payload = {
            "start_point": "page",
            "uuid": "page_uuid_1",
            "type": "get_recursive",
            "break_point": "block"
        }

        response = self.api_call(user_id=1, payload=payload)

        self.assertEqual(response.status_code, 404)
        expected = {"Error": "Error parsing operation"}
        self.assertEqual(response.json(), expected)

    def test_break_point_higher_than_start_point(self):
        payload = {
            "start_point": "page",
            "uuid": "page_uuid_1",
            "type": "get_recursive",
            "break_point": "space"
        }

        response = self.api_call(user_id=1, payload=payload)
        self.assertEqual(response.status_code, 404)
        expected = {"Error": "Error parsing operation"}
        self.assertEqual(response.json(), expected)

    def test_random_break_point(self):
        payload = {
            "start_point": "page",
            "uuid": "page_uuid_1",
            "type": "get_recursive",
            "break_point": "spaceee"
        }

        response = self.api_call(user_id=1, payload=payload)
        self.assertEqual(response.status_code, 404)
        expected = {"Error": "Error parsing operation"}
        self.assertEqual(response.json(), expected)


if __name__ == '__main__':
    main()
