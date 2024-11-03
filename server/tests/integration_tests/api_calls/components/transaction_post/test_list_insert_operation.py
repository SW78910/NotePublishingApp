import json
from unittest import TestCase, main
import requests
from typing import Any

from server.tests.integration_tests.jwt_engine import generate_test_token, generate_test_token_expired
from server.tests.integration_tests.routing import ApiCallsSql
from server.tests.integration_tests.urls import URLs
from server.tests.integration_tests.utils.sql_db_transaction import prime_database
from sqlalchemy.sql import text
from server.tests.integration_tests.test_db.test_db_engine import test_dal


class TestListInsertOperation(TestCase):

    def setUp(self) -> None:
        prime_database(route=ApiCallsSql.COMPONENTS, sql_file="core_components.sql")

    @staticmethod
    def generate_jwt(user_id) -> str:
        return generate_test_token(user_id=user_id)

    @staticmethod
    def generate_jwt_expired(user_id) -> str:
        return generate_test_token_expired(user_id=user_id)

    @classmethod
    def api_call(cls, user_id: int, payload: list[dict[Any, Any]], expired_jwt: bool = False) -> requests.Response:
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
        return requests.post(
            url=URLs().components + '/transactions/post',
            headers=headers,
            data=json.dumps(payload, indent=4)
        )

    def check_db(self, uuid: str, model: str, column_names: list[str]):
        sql_query = text(f'SELECT * FROM {model} WHERE uuid = :uuid;')
        params = {
            "uuid": uuid
        }

        with test_dal.engine.connect() as connection:
            result = connection.execute(sql_query, params)
            outcome = result.fetchone()

            if outcome is not None:
                outcome = dict(zip(column_names, outcome))
                return outcome
            else:
                self.assertEqual(True, False, "entry not found in db")

    def check_not_in_db(self, uuid: str, model: str):
        sql_query = text(f'SELECT * FROM {model} WHERE uuid = :uuid;')
        params = {
            "uuid": uuid
        }

        with test_dal.engine.connect() as connection:
            result = connection.execute(sql_query, params)
            outcome = result.fetchone()

            if outcome is None:
                return True
            else:
                self.assertEqual(True, False, "entry found in db")

    def test_list_insert_append_success(self):
        expected = [
          {
            "test_operation_id": {
              "children": [
                "block_uuid_1",
                "block_uuid_2",
                "block_4_uuid"
              ],
              "deleted": False,
              "deleted_at": None,
              "deleted_by_parent": False,
              "height": 300,
              "parent_uuid": "page_uuid_1",
              "properties": {
                "title": {
                  "rich_text": {
                    "annotations": {
                      "bold": False,
                      "italics": False,
                      "text_size": 18,
                      "underline": False
                    },
                    "rich_text_type": "text",
                    "text": {
                      "content": "User 1s Card 1",
                      "link": None
                    }
                  }
                }
              },
              "user_id": 1,
              "uuid": "card_uuid_1",
              "width": 400,
              "x_position": 0,
              "y_position": 0
            }
          }
        ]

        payload = [{
            "operation_id": "test_operation_id",
            "table": "card",
            "uuid": "card_uuid_1",
            "key": ["children"],
            "value": "block_4_uuid",
            "where": "append",
            "type": "list_insert"
        }]

        response = self.api_call(user_id=1, payload=payload)
        self.assertEqual(response.json(), expected)
        self.assertEqual(response.status_code, 201)

        column_names = ["id", "uuid", "user_id", "children", "parent_uuid", "properties",
                        "width", "height", "x_position", "y_position", "deleted", "deleted_at",
                        "deleted_by_parent"]
        outcome = self.check_db(uuid="card_uuid_1", model="card", column_names=column_names)
        self.assertEqual(outcome["children"], [
                "block_uuid_1",
                "block_uuid_2",
                "block_4_uuid"
              ])

    def test_list_insert_prepend_success(self):
        expected = [
          {
            "test_operation_id": {
              "children": [
                "block_4_uuid",
                "block_uuid_1",
                "block_uuid_2"
              ],
              "deleted": False,
              "deleted_at": None,
              "deleted_by_parent": False,
              "height": 300,
              "parent_uuid": "page_uuid_1",
              "properties": {
                "title": {
                  "rich_text": {
                    "annotations": {
                      "bold": False,
                      "italics": False,
                      "text_size": 18,
                      "underline": False
                    },
                    "rich_text_type": "text",
                    "text": {
                      "content": "User 1s Card 1",
                      "link": None
                    }
                  }
                }
              },
              "user_id": 1,
              "uuid": "card_uuid_1",
              "width": 400,
              "x_position": 0,
              "y_position": 0
            }
          }
        ]

        payload = [{
            "operation_id": "test_operation_id",
            "table": "card",
            "uuid": "card_uuid_1",
            "key": ["children"],
            "value": "block_4_uuid",
            "where": "prepend",
            "type": "list_insert"
        }]

        response = self.api_call(user_id=1, payload=payload)
        self.assertEqual(response.json(), expected)
        self.assertEqual(response.status_code, 201)

        column_names = ["id", "uuid", "user_id", "children", "parent_uuid", "properties",
                        "width", "height", "x_position", "y_position", "deleted", "deleted_at",
                        "deleted_by_parent"]
        outcome = self.check_db(uuid="card_uuid_1", model="card", column_names=column_names)
        self.assertEqual(outcome["children"], [
            "block_4_uuid",
            "block_uuid_1",
            "block_uuid_2"
        ])

    def test_list_insert_before_success(self):
        expected = [
          {
            "test_operation_id": {
              "children": [
                "block_uuid_1",
                "block_4_uuid",
                "block_uuid_2"
              ],
              "deleted": False,
              "deleted_at": None,
              "deleted_by_parent": False,
              "height": 300,
              "parent_uuid": "page_uuid_1",
              "properties": {
                "title": {
                  "rich_text": {
                    "annotations": {
                      "bold": False,
                      "italics": False,
                      "text_size": 18,
                      "underline": False
                    },
                    "rich_text_type": "text",
                    "text": {
                      "content": "User 1s Card 1",
                      "link": None
                    }
                  }
                }
              },
              "user_id": 1,
              "uuid": "card_uuid_1",
              "width": 400,
              "x_position": 0,
              "y_position": 0
            }
          }
        ]

        payload = [{
            "operation_id": "test_operation_id",
            "table": "card",
            "uuid": "card_uuid_1",
            "key": ["children"],
            "value": "block_4_uuid",
            "where": {"before": "block_uuid_2"},
            "type": "list_insert"
        }]

        response = self.api_call(user_id=1, payload=payload)
        self.assertEqual(response.json(), expected)
        self.assertEqual(response.status_code, 201)

        column_names = ["id", "uuid", "user_id", "children", "parent_uuid", "properties",
                        "width", "height", "x_position", "y_position", "deleted", "deleted_at",
                        "deleted_by_parent"]
        outcome = self.check_db(uuid="card_uuid_1", model="card", column_names=column_names)
        self.assertEqual(outcome["children"], [
                "block_uuid_1",
                "block_4_uuid",
                "block_uuid_2"
              ])

    def test_list_insert_after_success(self):
        expected = [
          {
            "test_operation_id": {
              "children": [
                "block_uuid_1",
                "block_4_uuid",
                "block_uuid_2"
              ],
              "deleted": False,
              "deleted_at": None,
              "deleted_by_parent": False,
              "height": 300,
              "parent_uuid": "page_uuid_1",
              "properties": {
                "title": {
                  "rich_text": {
                    "annotations": {
                      "bold": False,
                      "italics": False,
                      "text_size": 18,
                      "underline": False
                    },
                    "rich_text_type": "text",
                    "text": {
                      "content": "User 1s Card 1",
                      "link": None
                    }
                  }
                }
              },
              "user_id": 1,
              "uuid": "card_uuid_1",
              "width": 400,
              "x_position": 0,
              "y_position": 0
            }
          }
        ]

        payload = [{
            "operation_id": "test_operation_id",
            "table": "card",
            "uuid": "card_uuid_1",
            "key": ["children"],
            "value": "block_4_uuid",
            "where": {"after": "block_uuid_1"},
            "type": "list_insert"
        }]

        response = self.api_call(user_id=1, payload=payload)
        self.assertEqual(response.json(), expected)
        self.assertEqual(response.status_code, 201)

        column_names = ["id", "uuid", "user_id", "children", "parent_uuid", "properties", "deleted",
                        "width", "height", "x_position", "y_position", "deleted", "deleted_at",
                        "deleted_by_parent"]
        outcome = self.check_db(uuid="card_uuid_1", model="card", column_names=column_names)
        self.assertEqual(outcome["children"], [
                "block_uuid_1",
                "block_4_uuid",
                "block_uuid_2"
              ])

    def test_key_cant_be_deleted_or_deleted_at(self):
        payload = [{
            "operation_id": "test_operation_id",
            "table": "card",
            "uuid": "card_uuid_1",
            "key": ["deleted"],
            "value": "block_4_uuid",
            "where": "append",
            "type": "list_insert"
        }]

        response = self.api_call(user_id=1, payload=payload)
        self.assertEqual(response.json(), {
            "Error": "Error parsing operation"
        })
        self.assertEqual(response.status_code, 404)

        payload = [{
            "operation_id": "test_operation_id",
            "table": "card",
            "uuid": "card_uuid_1",
            "key": ["deleted_at"],
            "value": "block_4_uuid",
            "where": "append",
            "type": "list_insert"
        }]

        response = self.api_call(user_id=1, payload=payload)
        self.assertEqual(response.json(), {
            "Error": "Error parsing operation"
        })
        self.assertEqual(response.status_code, 404)

        payload = [{
            "operation_id": "test_operation_id",
            "table": "card",
            "uuid": "card_uuid_1",
            "key": ["deleted_by_parent"],
            "value": "block_4_uuid",
            "where": "append",
            "type": "list_insert"
        }]

        response = self.api_call(user_id=1, payload=payload)
        self.assertEqual(response.json(), {
            "Error": "Error parsing operation"
        })
        self.assertEqual(response.status_code, 404)

    def test_expired_jwt(self):
        payload = [{
            "operation_id": "test_operation_id",
            "table": "card",
            "uuid": "card_uuid_1",
            "key": ["children"],
            "value": "block_4_uuid",
            "where": "append",
            "type": "list_insert"
        }]

        response = self.api_call(user_id=1, payload=payload, expired_jwt=True)
        self.assertEqual(response.json(), {
            "Error": "JWT Invalid"
        })
        self.assertEqual(response.status_code, 401)

    def test_cant_preset_user_id(self):
        payload = [{
            "operation_id": "test_operation_id",
            "user_id": 1,
            "table": "card",
            "uuid": "card_uuid_1",
            "key": ["children"],
            "value": "block_4_uuid",
            "where": "append",
            "type": "list_insert"
        }]

        response = self.api_call(user_id=1, payload=payload)
        self.assertEqual(response.json(), {
            "Error": "Error parsing operation"
        })
        self.assertEqual(response.status_code, 404)

    def test_key_doesnt_point_to_list(self):
        payload = [{
            "operation_id": "test_operation_id",
            "table": "card",
            "uuid": "card_uuid_1",
            "key": ["height"],
            "value": "block_4_uuid",
            "where": "append",
            "type": "list_insert"
        }]

        response = self.api_call(user_id=1, payload=payload)
        self.assertEqual(response.json(), {
          "Message": "Field height is not a list",
          "error": "Bad Request"
        })
        self.assertEqual(response.status_code, 500)

    def test_wrong_table(self):
        payload = [{
            "operation_id": "test_operation_id",
            "table": "cardss",
            "uuid": "card_uuid_1",
            "key": ["children"],
            "value": "block_4_uuid",
            "where": "append",
            "type": "list_insert"
        }]

        response = self.api_call(user_id=1, payload=payload)

        self.assertEqual(response.json(), {
          "Message": "'cardss' is not a valid table type.",
          "error": "Bad Request"
        })
        self.assertEqual(response.status_code, 500)

    def test_wrong_uuid(self):
        payload = [{
            "operation_id": "test_operation_id",
            "table": "card",
            "uuid": "card_uuidd_1",
            "key": ["children"],
            "value": "block_4_uuid",
            "where": "append",
            "type": "list_insert"
        }]

        response = self.api_call(user_id=1, payload=payload)

        self.assertEqual(response.json(), {
          "Error": "Internal Server Error",
          "Message": "No row was found when one was required"
        })
        self.assertEqual(response.status_code, 500)

    def test_wrong_user(self):
        payload = [{
            "operation_id": "test_operation_id",
            "table": "card",
            "uuid": "card_uuid_1",
            "key": ["children"],
            "value": "block_4_uuid",
            "where": "append",
            "type": "list_insert"
        }]

        response = self.api_call(user_id=2, payload=payload)

        self.assertEqual(response.json(), {
            "Error": "Internal Server Error",
            "Message": "No row was found when one was required"
        })
        self.assertEqual(response.status_code, 500)

    def test_wrong_value_type(self):
        payload = [{
            "operation_id": "test_operation_id",
            "table": "card",
            "uuid": "card_uuid_1",
            "key": ["children"],
            "value": ["1"],
            "where": "append",
            "type": "list_insert"
        }]

        response = self.api_call(user_id=1, payload=payload)

        self.assertEqual(response.json()["Error"], "Internal Server Error")
        self.assertEqual(response.status_code, 500)

    def test_wrong_type(self):
        payload = [{
            "operation_id": "test_operation_id",
            "table": "card",
            "uuid": "card_uuid_1",
            "key": ["children"],
            "value": "block_uuid_4",
            "where": "append",
            "type": "list_inserttt"
        }]

        response = self.api_call(user_id=1, payload=payload)
        self.assertEqual(response.json(), {
            "Error": "Error parsing operation"
        })
        self.assertEqual(response.status_code, 404)

    def test_wrong_where(self):
        payload = [{
            "operation_id": "test_operation_id",
            "table": "card",
            "uuid": "card_uuid_1",
            "key": ["children"],
            "value": "block_uuid_4",
            "where": "appenddd",
            "type": "list_insert"
        }]

        response = self.api_call(user_id=1, payload=payload)
        self.assertEqual(response.json(), {
            "Error": "Error parsing operation"
        })
        self.assertEqual(response.status_code, 404)

    def test_extra_field(self):
        payload = [{
            "operation_id": "test_operation_id",
            "table": "card",
            "uuid": "card_uuid_1",
            "key": ["children"],
            "value": "block_uuid_4",
            "where": "append",
            "type": "list_insert",
            "extra": "extra"
        }]

        response = self.api_call(user_id=1, payload=payload)
        self.assertEqual(response.json(), {
            "Error": "Error parsing operation"
        })
        self.assertEqual(response.status_code, 404)


if __name__ == '__main__':
    main()
