import json
from unittest import TestCase, main
import requests
from typing import Any

from server.tests.integration_tests.jwt_engine import generate_test_token, generate_test_token_expired
from server.tests.integration_tests.routing import ApiCallsSql
from server.tests.integration_tests.urls import URLs
from server.tests.integration_tests.utils.sql_db_transaction import prime_database


get_deleted_success = [
  {
    "parent_title": "User 1s Deleted Space",
    "record": {
      "children": [
        "card_uuid_4",
        "card_uuid_5"
      ],
      "deleted": True,
      "deleted_at": "2024-10-03T12:00:00Z",
      "deleted_by_parent": False,
      "parent_uuid": "space_uuid_2",
      "properties": {
        "title": {
          "rich_text": {
            "annotations": {
              "bold": False,
              "italics": False,
              "text_size": 20,
              "underline": True
            },
            "rich_text_type": "text",
            "text": {
              "content": "User 1s Deleted Page",
              "link": None
            }
          }
        }
      },
      "user_id": 1,
      "uuid": "page_uuid_3",
      "version": 2
    },
    "table": "page",
    "uuid": "page_uuid_3"
  }
]


class TestGetDeleted(TestCase):

    def setUp(self) -> None:
        prime_database(route=ApiCallsSql.COMPONENTS, sql_file="get_deleted_in_space.sql")
        self.password = "test"

    @staticmethod
    def generate_jwt(user_id) -> str:
        return generate_test_token(user_id=user_id)

    @staticmethod
    def generate_jwt_expired(user_id) -> str:
        return generate_test_token_expired(user_id=user_id)

    @classmethod
    def api_call(cls, user_id: int, payload: dict[Any, Any], expired_jwt: bool = False) -> requests.Response:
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
            url=URLs().components + '/deleted/get/in-space',
            headers=headers,
            data=json.dumps(payload, indent=4)
        )

    def test_get_deleted(self):
        # Get the user id from the token
        payload = {
            "space_uuid": "space_uuid_2",
            "type": "get_deleted_in_space"
        }

        response = self.api_call(user_id=1, payload=payload)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), get_deleted_success)

    def test_expired_jwt(self):
        # Get the user id from the token
        payload = {
            "space_uuid": "space_uuid_2",
            "type": "get_deleted_in_space"
        }

        response = self.api_call(user_id=1, payload=payload, expired_jwt=True)
        self.assertEqual(response.json(), {
            "Error": "JWT Invalid"
        })
        self.assertEqual(response.status_code, 401)

    def test_get_deleted_no_items(self):
        # Get the user id from the token
        payload = {
            "space_uuid": "space_uuid_2",
            "type": "get_deleted_in_space"
        }

        response = self.api_call(user_id=2, payload=payload)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), [])

    def test_wrong_user(self):
        payload = {
            "space_uuid": "space_uuid_2",
            "type": "get_deleted_in_space"
        }

        response = self.api_call(user_id=3, payload=payload)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), [])

    def test_wrong_type(self):
        payload = {
            "space_uuid": "space_uuid_2",
            "type": "get_deleted_in_spaceeee"
        }

        response = self.api_call(user_id=1, payload=payload)
        self.assertEqual(response.status_code, 404)
        expected = {"Error": "Error parsing operation"}
        self.assertEqual(response.json(), expected)


if __name__ == '__main__':
    main()
