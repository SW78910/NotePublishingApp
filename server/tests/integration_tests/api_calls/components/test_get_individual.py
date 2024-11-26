import json
from unittest import TestCase, main
import requests
from typing import Any

from server.tests.integration_tests.jwt_engine import generate_test_token, generate_test_token_expired
from server.tests.integration_tests.routing import ApiCallsSql
from server.tests.integration_tests.urls import URLs
from server.tests.integration_tests.utils.sql_db_transaction import prime_database


expected_site_1 = {
  "record": {
    "children": [
      "space_uuid_1",
      "space_uuid_2"
    ],
    "private_url": "private_url_1",
    "properties": {
      "bio": {
        "rich_text": {
          "annotations": {
            "bold": False,
            "italics": False,
            "text_size": 12,
            "underline": False
          },
          "rich_text_type": "text",
          "text": {
            "content": "Welcome to my site!",
            "link": None
          }
        }
      },
      "title": {
        "rich_text": {
          "annotations": {
            "bold": False,
            "italics": False,
            "text_size": 32,
            "underline": False
          },
          "rich_text_type": "text",
          "text": {
            "content": "User 1s Site",
            "link": None
          }
        }
      }
    },
    "public_url": "public_url_1",
    "user_id": 1,
    "uuid": "site_uuid_1",
    "version": 0
  },
  "table": "site",
  "uuid": "site_uuid_1"
}

expected_space_3 = {
  "record": {
    "active": True,
    "children": [
      "page_uuid_4"
    ],
    "deleted": False,
    "deleted_at": None,
    "deleted_by_parent": False,
    "parent_uuid": "site_uuid_2",
    "properties": {
      "bio": {
        "rich_text": {
          "annotations": {
            "bold": False,
            "italics": True,
            "text_size": 12,
            "underline": True
          },
          "rich_text_type": "text",
          "text": {
            "content": "User 2s space bio",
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
            "content": "User 2s Space",
            "link": None
          }
        }
      }
    },
    "user_id": 2,
    "uuid": "space_uuid_3",
    "version": 0
  },
  "table": "space",
  "uuid": "space_uuid_3"
}

expected_page_4 = {
  "record": {
    "children": [],
    "deleted": False,
    "deleted_at": None,
    "deleted_by_parent": False,
    "parent_uuid": "space_uuid_3",
    "properties": {
      "title": {
        "rich_text": {
          "annotations": {
            "bold": True,
            "italics": False,
            "text_size": 20,
            "underline": True
          },
          "rich_text_type": "text",
          "text": {
            "content": "User 2s Page",
            "link": None
          }
        }
      }
    },
    "user_id": 2,
    "uuid": "page_uuid_4",
    "version": 0
  },
  "table": "page",
  "uuid": "page_uuid_4"
}

expected_card_3 = {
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
}

expected_block_1 = {
  "record": {
    "children": [],
    "deleted": False,
    "deleted_at": None,
    "deleted_by_parent": False,
    "parent_block_uuid": None,
    "parent_card_uuid": "card_uuid_1",
    "properties": {
      "properties": {
        "rich_text": {
          "annotations": {
            "bold": False,
            "italics": False,
            "text_size": 12,
            "underline": False
          },
          "rich_text_type": "text",
          "text": {
            "content": "User 1s Block 1",
            "link": None
          }
        }
      },
      "type": "paragraph"
    },
    "user_id": 1,
    "uuid": "block_uuid_1",
    "version": 0
  },
  "table": "block",
  "uuid": "block_uuid_1"
}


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
            url=URLs().components + '/individual/get',
            headers=headers,
            data=json.dumps(payload, indent=4)
        )

    def test_get_individual_site(self):
        # Get the user id from the token
        payload = {
            "table": "site",
            "uuid": "site_uuid_1",
            "type": "get_individual"
        }

        response = self.api_call(user_id=1, payload=payload)
        self.assertEqual(response.json(), expected_site_1)
        self.assertEqual(response.status_code, 200)

    def test_get_individual_space(self):
        # Get the user id from the token
        payload = {
            "table": "space",
            "uuid": "space_uuid_3",
            "type": "get_individual"
        }

        response = self.api_call(user_id=2, payload=payload)
        self.assertEqual(response.json(), expected_space_3)
        self.assertEqual(response.status_code, 200)

    def test_get_individual_page_with_conditions(self):
        # Get the user id from the token
        payload = {
            "table": "page",
            "uuid": "page_uuid_4",
            "type": "get_individual",
            "conditions": [("deleted", False), ("parent_uuid", "space_uuid_3")]
        }

        response = self.api_call(user_id=2, payload=payload)
        self.assertEqual(response.json(), expected_page_4)
        self.assertEqual(response.status_code, 200)

    def test_get_individual_card_with_conditions(self):
        # Get the user id from the token
        payload = {
            "table": "card",
            "uuid": "card_uuid_3",
            "type": "get_individual",
            "conditions": [("deleted", True), ("deleted_by_parent", False), ("height", 400)]
        }

        response = self.api_call(user_id=1, payload=payload)
        self.assertEqual(response.json(), expected_card_3)
        self.assertEqual(response.status_code, 200)

    def test_get_individual_block(self):
        # Get the user id from the token
        payload = {
            "table": "block",
            "uuid": "block_uuid_1",
            "type": "get_individual"
        }

        response = self.api_call(user_id=1, payload=payload)
        self.assertEqual(response.json(), expected_block_1)
        self.assertEqual(response.status_code, 200)

    def test_expired_jwt(self):
        # Get the user id from the token
        payload = {
            "table": "block",
            "uuid": "block_uuid_1",
            "type": "get_individual"
        }

        response = self.api_call(user_id=1, payload=payload, expired_jwt=True)
        self.assertEqual(response.json(), {
            "Error": "JWT Invalid"
        })
        self.assertEqual(response.status_code, 401)

    def test_wrong_conditions(self):
        # Get the user id from the token
        payload = {
            "table": "card",
            "uuid": "card_uuid_3",
            "type": "get_individual",
            "conditions": [("deleted", True), ("height", 600)]
        }

        response = self.api_call(user_id=1, payload=payload)
        self.assertEqual(response.json(), {
          "Error": "Internal Server Error",
          "Message": "No row was found when one was required"
        })
        self.assertEqual(response.status_code, 500)

    def test_wrong_user(self):
        payload = {
            "table": "site",
            "uuid": "site_uuid_1",
            "type": "get_individual"
        }

        response = self.api_call(user_id=3, payload=payload)
        self.assertEqual(response.status_code, 500)
        self.assertEqual(response.json(), {
            "Error": "Internal Server Error",
            "Message": "No row was found when one was required"
        })

    def test_wrong_uuid(self):
        payload = {
            "table": "page",
            "uuid": "site_uuid_6",
            "type": "get_individual"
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
            "type": "get_individual"
        }

        response = self.api_call(user_id=1, payload=payload)
        self.assertEqual(response.status_code, 404)
        self.assertEqual(response.json(), {'Error': 'Error parsing operation'})

    def test_wrong_type(self):
        payload = {
            "start_point": "page",
            "uuid": "page_uuid_1",
            "type": "get_individuall"
        }

        response = self.api_call(user_id=1, payload=payload)
        self.assertEqual(response.status_code, 404)
        expected = {"Error": "Error parsing operation"}
        self.assertEqual(response.json(), expected)


if __name__ == '__main__':
    main()
