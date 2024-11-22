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


class HardDeleteOperation(TestCase):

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

    def test_hard_delete_success(self):
        expected = {
            "txId": "hard_delete_id",
            "success": True
        }

        payload = {
            "txId": "hard_delete_id",
            "operations": [{
                "table": "page",
                "uuid": "page_uuid_3",
                "type": "hard_delete"
            }]
        }

        response = self.api_call(user_id=1, payload=payload)
        self.assertEqual(response.json(), expected)
        self.assertEqual(response.status_code, 201)

        self.check_not_in_db(uuid="page_uuid_3", model="page")
        self.check_not_in_db(uuid="card_uuid_4", model="card")
        self.check_not_in_db(uuid="card_uuid_5", model="card")
        self.check_not_in_db(uuid="block_uuid_5", model="block")

    def test_hard_delete_component_not_soft_deleted(self):
        payload = {
            "txId": "hard_delete_id",
            "operations": [{
                "table": "space",
                "uuid": "space_uuid_1",
                "type": "hard_delete"
            }]
        }

        response = self.api_call(user_id=1, payload=payload)
        self.assertEqual(response.json(), {
          "Error": "Bad Request",
          "Message": "Component with uuid: space_uuid_1 isn't deleted. Soft delete before hard deleting."
        })
        self.assertEqual(response.status_code, 500)

        space_column_names = ["id", "uuid", "user_id", "version", "children", "parent_uuid", "properties", "active",
                              "deleted", "deleted_at", "deleted_by_parent"]
        page_column_names = ["id", "uuid", "user_id", "version", "children", "parent_uuid", "properties", "deleted",
                             "deleted_at", "deleted_by_parent"]

        self.check_db(uuid="space_uuid_1", model="space", column_names=space_column_names)
        self.check_db(uuid="page_uuid_1", model="page", column_names=page_column_names)

    def test_cant_delete_site(self):
        payload = {
            "txId": "hard_delete_id",
            "operations": [{
                "table": "site",
                "uuid": "site_uuid_1",
                "type": "hard_delete"
            }]
        }

        response = self.api_call(user_id=1, payload=payload)

        self.assertEqual(response.json(), {'Error': 'Error parsing operation'})
        self.assertEqual(response.status_code, 404)

        site_column_names = ["id", "uuid", "user_id", "version", "children", "private_url", "public_url", "properties"]
        self.check_db(uuid="site_uuid_1", model="site", column_names=site_column_names)

    def test_expired_jwt(self):
        payload = {
            "txId": "hard_delete_id",
            "operations": [{
                "table": "page",
                "uuid": "page_uuid_3",
                "type": "hard_delete"
            }]
        }

        response = self.api_call(user_id=1, payload=payload, expired_jwt=True)

        self.assertEqual(response.json(), {
          "Error": "JWT Invalid"
        })
        self.assertEqual(response.status_code, 401)

        page_column_names = ["id", "uuid", "user_id", "version", "children", "parent_uuid", "properties", "deleted",
                             "deleted_at", "deleted_by_parent"]
        self.check_db(uuid="page_uuid_3", model="page", column_names=page_column_names)

    def test_pass_in_user_id(self):
        payload = {
            "txId": "hard_delete_id",
            "operations": [{
                "table": "page",
                "uuid": "page_uuid_3",
                "type": "hard_delete",
                "user_id": 1
            }]
        }

        response = self.api_call(user_id=1, payload=payload)
        self.assertEqual(response.json(), {'Error': 'Error parsing operation'})
        self.assertEqual(response.status_code, 404)

        page_column_names = ["id", "uuid", "user_id", "version", "children", "parent_uuid", "properties", "deleted",
                             "deleted_at", "deleted_by_parent"]
        self.check_db(uuid="page_uuid_3", model="page", column_names=page_column_names)

    def test_wrong_operation(self):
        payload = {
            "txId": "hard_delete_id",
            "operations": [{
                "table": "page",
                "uuid": "page_uuid_3",
                "type": "hard_delete",
                "extra": "extra"
            }]
        }

        response = self.api_call(user_id=1, payload=payload)
        self.assertEqual(response.json(), {'Error': 'Error parsing operation'})
        self.assertEqual(response.status_code, 404)

        page_column_names = ["id", "uuid", "user_id", "version", "children", "parent_uuid", "properties", "deleted",
                             "deleted_at", "deleted_by_parent"]
        self.check_db(uuid="page_uuid_3", model="page", column_names=page_column_names)

    def test_wrong_transaction(self):
        payload = {
            "txId": "hard_delete_id",
            "extra": "ss",
            "operations": [{
                "table": "page",
                "uuid": "page_uuid_3",
                "type": "hard_delete",
            }]
        }

        response = self.api_call(user_id=1, payload=payload)
        self.assertEqual(response.json(), {'Error': 'Error parsing transaction'})
        self.assertEqual(response.status_code, 404)

        page_column_names = ["id", "uuid", "user_id", "version", "children", "parent_uuid", "properties", "deleted",
                             "deleted_at", "deleted_by_parent"]
        self.check_db(uuid="page_uuid_3", model="page", column_names=page_column_names)

    def test_wrong_user(self):
        payload = {
            "txId": "hard_delete_id",
            "operations": [{
                "table": "page",
                "uuid": "page_uuid_3",
                "type": "hard_delete",
            }]
        }

        response = self.api_call(user_id=2, payload=payload)
        self.assertEqual(response.json(), {'Error': 'Bad Request', 'Message': 'No Page found with uuid page_uuid_3'})
        self.assertEqual(response.status_code, 500)

        page_column_names = ["id", "uuid", "user_id", "version", "children", "parent_uuid", "properties", "deleted",
                             "deleted_at", "deleted_by_parent"]
        self.check_db(uuid="page_uuid_3", model="page", column_names=page_column_names)

    def test_wrong_uuid(self):
        payload = {
            "txId": "hard_delete_id",
            "operations": [{
                "table": "page",
                "uuid": "page_uuid_4",
                "type": "hard_delete",
            }]
        }

        response = self.api_call(user_id=1, payload=payload)
        self.assertEqual(response.json(), {'Error': 'Bad Request', 'Message': 'No Page found with uuid page_uuid_4'})
        self.assertEqual(response.status_code, 500)


if __name__ == '__main__':
    main()
