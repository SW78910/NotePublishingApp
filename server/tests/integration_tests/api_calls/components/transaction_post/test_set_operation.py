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


class TestSetOperation(TestCase):

    def setUp(self) -> None:
        prime_database(route=ApiCallsSql.COMPONENTS, sql_file="core_components.sql")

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

    def test_set_success(self):
        expected = {"txId": "set_transaction_id", "success": True}

        payload = {
            "txId": "set_transaction_id",
            "operations": [{
                "table": "block",
                "uuid": "block_uuid_1",
                "key": ["properties", "properties", "rich_text", "text", "content"],
                "value": "test_block_content",
                "type": "set"
            }]
        }

        response = self.api_call(user_id=1, payload=payload)

        self.assertEqual(response.json(), expected)
        self.assertEqual(response.status_code, 201)

        column_names = ["id", "uuid", "user_id", "version", "properties", "children", "parent_block_uuid",
                        "parent_card_uuid", "deleted", "deleted_at", "deleted_by_parent"]
        outcome = self.check_db(uuid="block_uuid_1", model="block", column_names=column_names)
        self.assertEqual(outcome["properties"]["properties"]["rich_text"]["text"]["content"], "test_block_content")
        self.assertEqual(outcome["version"], 1)

    def test_key_cant_be_deleted_or_deleted_at(self):
        payload = {
            "txId": "set_transaction_id",
            "operations": [{
                "table": "block",
                "uuid": "block_uuid_1",
                "key": ["deleted"],
                "value": "test_block_content",
                "type": "set"
            }]
        }

        response = self.api_call(user_id=1, payload=payload)
        self.assertEqual(response.json(), {
            "Error": "Error parsing operation"
        })
        self.assertEqual(response.status_code, 404)

        payload = {
            "txId": "set_transaction_id",
            "operations": [{
                "table": "block",
                "uuid": "block_uuid_1",
                "key": ["deleted_at"],
                "value": "test_block_content",
                "type": "set"
            }]
        }

        response = self.api_call(user_id=1, payload=payload)
        self.assertEqual(response.json(), {
            "Error": "Error parsing operation"
        })
        self.assertEqual(response.status_code, 404)

        payload = {
            "txId": "set_transaction_id",
            "operations": [{
                "table": "block",
                "uuid": "block_uuid_1",
                "key": ["deleted_by_parent"],
                "value": "test_block_content",
                "type": "set"
            }]
        }

        response = self.api_call(user_id=1, payload=payload)
        self.assertEqual(response.json(), {
            "Error": "Error parsing operation"
        })
        self.assertEqual(response.status_code, 404)

    def test_jwt_expired(self):
        payload = {
            "txId": "set_transaction_id",
            "operations": [{
                "table": "block",
                "uuid": "block_uuid_1",
                "key": ["properties", "properties", "rich_text", "text", "content"],
                "value": "test_block_content",
                "type": "set"
            }]
        }

        response = self.api_call(user_id=1, payload=payload, expired_jwt=True)
        self.assertEqual(response.json(), {
            "Error": "JWT Invalid"
        })
        self.assertEqual(response.status_code, 401)

    def test_cant_preset_user_id(self):
        payload = {
            "txId": "set_transaction_id",
            "operations": [{
                "user_id": 1,
                "table": "block",
                "uuid": "block_uuid_1",
                "key": ["properties", "properties", "rich_text", "text", "content"],
                "value": "test_block_content",
                "type": "set"
            }]
        }

        response = self.api_call(user_id=1, payload=payload)
        self.assertEqual(response.json(), {
            "Error": "Error parsing operation"
        })
        self.assertEqual(response.status_code, 404)

    def test_key_points_to_list(self):
        payload = {
            "txId": "set_transaction_id",
            "operations": [{
                "table": "block",
                "uuid": "block_uuid_1",
                "key": ["children"],
                "value": "test_block_content",
                "type": "set"
            }]
        }

        response = self.api_call(user_id=1, payload=payload)
        self.assertEqual(response.json(), {
          "Error": "Internal Server Error",
          "Message": "Cannot set a value on a list at key 'children'."
        })
        self.assertEqual(response.status_code, 500)

    def test_wrong_table(self):
        payload = {
            "txId": "set_transaction_id",
            "operations": [{
                "table": "blockk",
                "uuid": "block_uuid_1",
                "key": ["properties", "properties", "rich_text", "text", "content"],
                "value": "test_block_content",
                "type": "set"
            }]
        }

        response = self.api_call(user_id=1, payload=payload)
        self.assertEqual(response.json(), {
          "Message": "'blockk' is not a valid table type.",
          "Error": "Bad Request"
        })
        self.assertEqual(response.status_code, 500)

    def test_wrong_uuid(self):
        payload = {
            "txId": "set_transaction_id",
            "operations": [{
                "table": "block",
                "uuid": "block_uuid_7",
                "key": ["properties", "properties", "rich_text", "text", "content"],
                "value": "test_block_content",
                "type": "set"
            }]
        }

        response = self.api_call(user_id=1, payload=payload)

        self.assertEqual(response.json(), {
          "Error": "Internal Server Error",
          "Message": "No row was found when one was required"
        })
        self.assertEqual(response.status_code, 500)

    def test_wrong_user(self):
        payload = {
            "txId": "set_transaction_id",
            "operations": [{
                "table": "block",
                "uuid": "block_uuid_1",
                "key": ["properties", "properties", "rich_text", "text", "content"],
                "value": "test_block_content",
                "type": "set"
            }]
        }

        response = self.api_call(user_id=2, payload=payload)

        self.assertEqual(response.json(), {
            "Error": "Internal Server Error",
            "Message": "No row was found when one was required"
        })
        self.assertEqual(response.status_code, 500)

    def test_wrong_value_type(self):
        payload = {
            "txId": "set_transaction_id",
            "operations": [{
                "table": "block",
                "uuid": "block_uuid_1",
                "key": ["properties", "properties", "rich_text", "text", "content"],
                "value": 1,
                "type": "set"
            }]
        }

        response = self.api_call(user_id=1, payload=payload)

        self.assertEqual(response.json()["Error"], "Bad Request")
        self.assertEqual(response.status_code, 500)

    def test_wrong_type(self):
        payload = {
            "txId": "set_transaction_id",
            "operations": [{
                "table": "block",
                "uuid": "block_uuid_1",
                "key": ["properties", "properties", "rich_text", "text", "content"],
                "value": "test_block_content",
                "type": "sett"
            }]
        }

        response = self.api_call(user_id=1, payload=payload)
        self.assertEqual(response.json(), {
            "Error": "Error parsing operation"
        })
        self.assertEqual(response.status_code, 404)

    def test_extra_field_operation(self):
        payload = {
            "txId": "set_transaction_id",
            "operations": [{
                "table": "block",
                "uuid": "block_uuid_1",
                "key": ["properties", "properties", "rich_text", "text", "content"],
                "value": "test_block_content",
                "type": "set",
                "extra": "extra"
            }]
        }

        response = self.api_call(user_id=1, payload=payload)
        self.assertEqual(response.json(), {
            "Error": "Error parsing operation"
        })
        self.assertEqual(response.status_code, 404)

    def test_update_uuid(self):
        payload = {
            "txId": "set_transaction_id",
            "operations": [{
                "table": "block",
                "uuid": "block_uuid_1",
                "key": ["uuid"],
                "value": "test_block_content",
                "type": "set"
            }]
        }

        response = self.api_call(user_id=1, payload=payload)
        self.assertEqual(response.json()["Error"], "KeyError")
        self.assertEqual(response.status_code, 500)

    def test_update_user_id(self):
        payload = {
            "txId": "set_transaction_id",
            "operations": [{
                "table": "block",
                "uuid": "block_uuid_1",
                "key": ["user_id"],
                "value": 4,
                "type": "set"
            }]
        }

        response = self.api_call(user_id=1, payload=payload)
        self.assertEqual(response.json()["Error"], "KeyError")
        self.assertEqual(response.status_code, 500)

    def test_wrong_transaction(self):
        payload = {
            "txId": "set_transaction_id",
            "extra": "extra",
            "operations": [{
                "table": "block",
                "uuid": "block_uuid_1",
                "key": ["properties", "properties", "rich_text", "text", "content"],
                "value": "test_block_content",
                "type": "set"
            }]
        }

        response = self.api_call(user_id=1, payload=payload)
        self.assertEqual(response.json(), {
            "Error": "Error parsing transaction"
        })
        self.assertEqual(response.status_code, 404)

    def test_cant_update_version(self):
        payload = {
            "txId": "set_transaction_id",
            "operations": [{
                "table": "block",
                "uuid": "block_uuid_1",
                "key": ["version"],
                "value": "test_block_content",
                "type": "set"
            }]
        }

        response = self.api_call(user_id=1, payload=payload)
        self.assertEqual(response.json(), {
            "Error": "Error parsing operation"
        })
        self.assertEqual(response.status_code, 404)


if __name__ == '__main__':
    main()
