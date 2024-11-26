import json
from unittest import TestCase, main
import requests
from typing import Any

from server.tests.integration_tests.jwt_engine import generate_test_token, generate_test_token_expired
from server.tests.integration_tests.routing import ApiCallsSql
from server.tests.integration_tests.urls import URLs
from server.tests.integration_tests.utils.sql_db_transaction import prime_database


deleted_spaces = [{
    "record": {
      "active": False,
      "children": [
        "page_uuid_3"
      ],
      "deleted": True,
      "deleted_at": "2024-10-03T12:00:00Z",
      "deleted_by_parent": False,
      "parent_uuid": "site_uuid_1",
      "properties": {
        "bio": {
          "rich_text": {
            "annotations": {
              "bold": True,
              "italics": True,
              "text_size": 12,
              "underline": False
            },
            "rich_text_type": "text",
            "text": {
              "content": "This is a deleted space",
              "link": None
            }
          }
        },
        "title": {
          "rich_text": {
            "annotations": {
              "bold": False,
              "italics": False,
              "text_size": 24,
              "underline": True
            },
            "rich_text_type": "text",
            "text": {
              "content": "User 1s Deleted Space",
              "link": None
            }
          }
        }
      },
      "user_id": 1,
      "uuid": "space_uuid_2",
      "version": 1
    },
    "table": "space",
    "uuid": "space_uuid_2"
  }]

deleted_cards = [
  {
    "record": {
      "children": [
        "block_uuid_4"
      ],
      "deleted": True,
      "deleted_at": "2024-10-01T12:00:00Z",
      "deleted_by_parent": False,
      "height": 400,
      "parent_uuid": "page_uuid_2",
      "properties": {
        "title": {
          "rich_text": {
            "annotations": {
              "bold": False,
              "italics": True,
              "text_size": 18,
              "underline": False
            },
            "rich_text_type": "text",
            "text": {
              "content": "User 1s Deleted Card 3",
              "link": None
            }
          }
        }
      },
      "user_id": 1,
      "uuid": "card_uuid_3",
      "version": 1,
      "width": 500,
      "x_position": 50,
      "y_position": 50
    },
    "table": "card",
    "uuid": "card_uuid_3"
  },
  {
    "record": {
      "children": [
        "block_uuid_5"
      ],
      "deleted": True,
      "deleted_at": "2024-10-02T12:00:00Z",
      "deleted_by_parent": False,
      "height": 300,
      "parent_uuid": "page_uuid_3",
      "properties": {
        "title": {
          "rich_text": {
            "annotations": {
              "bold": False,
              "italics": False,
              "text_size": 18,
              "underline": True
            },
            "rich_text_type": "text",
            "text": {
              "content": "User 1s Deleted Card 5",
              "link": None
            }
          }
        }
      },
      "user_id": 1,
      "uuid": "card_uuid_5",
      "version": 0,
      "width": 400,
      "x_position": 100,
      "y_position": 100
    },
    "table": "card",
    "uuid": "card_uuid_5"
  }]


class TestGetIndividual(TestCase):

    def setUp(self) -> None:
        prime_database(route=ApiCallsSql.COMPONENTS, sql_file="core_components.sql")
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
            url=URLs().components + '/all/conditions/get',
            headers=headers,
            data=json.dumps(payload, indent=4)
        )

    def test_get_deleted_spaces(self):
        payload = {
            "table": "space",
            "conditions": [("deleted", True)],
            "type": "get_all_conditions"
        }

        response = self.api_call(user_id=1, payload=payload)
        self.assertEqual(response.json(), deleted_spaces)
        self.assertEqual(response.status_code, 200)

    def test_get_deleted_cards(self):
        payload = {
            "table": "card",
            "conditions": [("deleted", True), ("deleted_by_parent", False)],
            "type": "get_all_conditions"
        }

        response = self.api_call(user_id=1, payload=payload)
        self.assertEqual(response.json(), deleted_cards)
        self.assertEqual(response.status_code, 200)

    def test_expired_jwt(self):
        payload = {
            "table": "card",
            "conditions": [("deleted", True), ("deleted_by_parent", False)],
            "type": "get_all_conditions"
        }

        response = self.api_call(user_id=1, payload=payload, expired_jwt=True)
        self.assertEqual(response.json(), {
            "Error": "JWT Invalid"
        })
        self.assertEqual(response.status_code, 401)

    def test_wrong_conditions(self):
        payload = {
            "table": "card",
            "conditions": [("deleted", False), ("deleted_by_parent", True)],
            "type": "get_all_conditions"
        }

        response = self.api_call(user_id=1, payload=payload)
        self.assertEqual(response.json(), [])
        self.assertEqual(response.status_code, 200)

    def test_right_conditions_wrong_user(self):
        payload = {
            "table": "card",
            "conditions": [("deleted", False), ("deleted_by_parent", True)],
            "type": "get_all_conditions"
        }

        response = self.api_call(user_id=1, payload=payload)
        self.assertEqual(response.json(), [])
        self.assertEqual(response.status_code, 200)

    def test_wrong_type(self):
        payload = {
            "table": "card",
            "conditions": [("deleted", False), ("deleted_by_parent", True)],
            "type": "get_all_conditionsss"
        }

        response = self.api_call(user_id=1, payload=payload)
        self.assertEqual(response.status_code, 404)
        self.assertEqual(response.json(), {
          "Error": "Error parsing operation"
        })

    def test_wrong_table(self):
        payload = {
            "table": "carddsss",
            "conditions": [("deleted", False), ("deleted_by_parent", True)],
            "type": "get_all_conditions"
        }

        response = self.api_call(user_id=1, payload=payload)
        self.assertEqual(response.status_code, 500)
        self.assertEqual(response.json(), {
          "Error": "Bad Request",
          "Message": "'carddsss' is not a valid table type."
        })

    def test_user_id_cant_be_in_conditions(self):
        payload = {
            "table": "card",
            "conditions": [("deleted", False), ("user_id", 1)],
            "type": "get_all_conditions"
        }

        response = self.api_call(user_id=1, payload=payload)
        self.assertEqual(response.status_code, 404)
        self.assertEqual(response.json(), {
          "Error": "Error parsing operation"
        })


if __name__ == '__main__':
    main()
