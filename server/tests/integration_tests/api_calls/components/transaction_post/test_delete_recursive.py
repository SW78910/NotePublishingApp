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


class TestUndeleteRecursive(TestCase):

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

    def test_delete_recursive_success(self):
        expected = {
            "txId": "delete_recursive_id",
            "success": True
        }

        payload = {
            "txId": "delete_recursive_id",
            "operations": [{
                "start_table": "space",
                "uuid": "space_uuid_1",
                "deletion_time": "2024-12-01 12:00:00+00:00",
                "type": "delete_recursive"
            }]
        }

        response = self.api_call(user_id=1, payload=payload)
        self.assertEqual(response.json(), expected)
        self.assertEqual(response.status_code, 201)

        space_column_names = ["id", "uuid", "user_id", "version", "children", "parent_uuid", "properties", "active",
                              "deleted", "deleted_at", "deleted_by_parent"]
        page_column_names = ["id", "uuid", "user_id", "version", "children", "parent_uuid", "properties", "deleted",
                             "deleted_at", "deleted_by_parent"]
        card_column_names = ["id", "uuid", "user_id", "version", "children", "parent_uuid", "properties",
                             "width", "height", "x_position", "y_position", "deleted", "deleted_at",
                             "deleted_by_parent"]
        block_column_names = ["id", "uuid", "user_id", "version", "properties", "children", "parent_block_uuid",
                              "parent_card_uuid", "deleted", "deleted_at", "deleted_by_parent"]

        space = self.check_db(uuid="space_uuid_1", model="space", column_names=space_column_names)
        page_1 = self.check_db(uuid="page_uuid_1", model="page", column_names=page_column_names)
        page_2 = self.check_db(uuid="page_uuid_2", model="page", column_names=page_column_names)
        card_1 = self.check_db(uuid="card_uuid_1", model="card", column_names=card_column_names)
        card_2 = self.check_db(uuid="card_uuid_2", model="card", column_names=card_column_names)
        card_3 = self.check_db(uuid="card_uuid_3", model="card", column_names=card_column_names)
        block_1 = self.check_db(uuid="block_uuid_1", model="block", column_names=block_column_names)
        block_2 = self.check_db(uuid="block_uuid_2", model="block", column_names=block_column_names)
        block_3 = self.check_db(uuid="block_uuid_3", model="block", column_names=block_column_names)
        block_4 = self.check_db(uuid="block_uuid_4", model="block", column_names=block_column_names)

        self.assertEqual(space["deleted"], True)
        self.assertEqual(space["deleted_at"].isoformat(), "2024-12-01T12:00:00+00:00")
        self.assertEqual(space["deleted_by_parent"], False)
        self.assertEqual(space["version"], 1)

        self.assertEqual(page_1["deleted"], True)
        self.assertEqual(page_1["deleted_at"].isoformat(), "2024-12-01T12:00:00+00:00")
        self.assertEqual(page_1["deleted_by_parent"], True)
        self.assertEqual(page_1["version"], 1)

        self.assertEqual(page_2["deleted"], True)
        self.assertEqual(page_2["deleted_at"].isoformat(), "2024-12-01T12:00:00+00:00")
        self.assertEqual(page_2["deleted_by_parent"], True)
        self.assertEqual(page_2["version"], 2)

        self.assertEqual(card_1["deleted"], True)
        self.assertEqual(card_1["deleted_at"].isoformat(), "2024-12-01T12:00:00+00:00")
        self.assertEqual(card_1["deleted_by_parent"], True)
        self.assertEqual(card_1["version"], 1)

        self.assertEqual(card_2["deleted"], True)
        self.assertEqual(card_2["deleted_at"].isoformat(), "2024-12-01T12:00:00+00:00")
        self.assertEqual(card_2["deleted_by_parent"], True)
        self.assertEqual(card_2["version"], 1)

        # Already deleted
        self.assertEqual(card_3["deleted"], True)
        self.assertEqual(card_3["deleted_at"].isoformat(), "2024-10-01T12:00:00+00:00")
        self.assertEqual(card_3["deleted_by_parent"], False)
        self.assertEqual(card_3["version"], 1)

        self.assertEqual(block_1["deleted"], True)
        self.assertEqual(block_1["deleted_at"].isoformat(), "2024-12-01T12:00:00+00:00")
        self.assertEqual(block_1["deleted_by_parent"], True)
        self.assertEqual(block_1["version"], 1)

        self.assertEqual(block_2["deleted"], True)
        self.assertEqual(block_2["deleted_at"].isoformat(), "2024-12-01T12:00:00+00:00")
        self.assertEqual(block_2["deleted_by_parent"], True)
        self.assertEqual(block_2["version"], 1)

        self.assertEqual(block_3["deleted"], True)
        self.assertEqual(block_3["deleted_at"].isoformat(), "2024-12-01T12:00:00+00:00")
        self.assertEqual(block_3["deleted_by_parent"], True)
        self.assertEqual(block_3["version"], 1)

        # Already deleted - nested under card 3
        self.assertEqual(block_4["deleted"], True)
        self.assertEqual(block_4["deleted_at"].isoformat(), "2024-10-01T12:00:00+00:00")
        self.assertEqual(block_4["deleted_by_parent"], True)
        self.assertEqual(block_4["version"], 1)

    def test_delete_already_deleted(self):
        payload = {
            "txId": "delete_recursive_id",
            "operations": [{
                "start_table": "card",
                "uuid": "card_uuid_3",
                "deletion_time": "2024-12-01 12:00:00+00:00",
                "type": "delete_recursive"
            }]
        }

        response = self.api_call(user_id=1, payload=payload)
        self.assertEqual(response.json(), {'Message': 'Record Map with uuid - block_uuid_4 in tree is already deleted '
                                                      'and not in a separate operation.', 'Error': 'Bad Request'})
        self.assertEqual(response.status_code, 500)

        card_column_names = ["id", "uuid", "user_id", "version", "children", "parent_uuid", "properties",
                             "width", "height", "x_position", "y_position", "deleted", "deleted_at",
                             "deleted_by_parent"]
        block_column_names = ["id", "uuid", "user_id", "version", "properties", "children", "parent_block_uuid",
                              "parent_card_uuid", "deleted", "deleted_at", "deleted_by_parent"]

        card_3 = self.check_db(uuid="card_uuid_3", model="card", column_names=card_column_names)
        block_4 = self.check_db(uuid="block_uuid_4", model="block", column_names=block_column_names)

        self.assertEqual(card_3["deleted"], True)
        self.assertEqual(card_3["deleted_at"].isoformat(), "2024-10-01T12:00:00+00:00")
        self.assertEqual(card_3["deleted_by_parent"], False)

        self.assertEqual(block_4["deleted"], True)
        self.assertEqual(block_4["deleted_at"].isoformat(), "2024-10-01T12:00:00+00:00")
        self.assertEqual(block_4["deleted_by_parent"], True)

    def test_expired_jwt(self):
        payload = {
            "txId": "delete_recursive_id",
            "operations": [{
                "start_table": "page",
                "uuid": "page_uuid_1",
                "deletion_time": "2024-12-01 12:00:00+00:00",
                "type": "delete_recursive"
            }]
        }

        response = self.api_call(user_id=1, payload=payload, expired_jwt=True)

        self.assertEqual(response.json(), {
          "Error": "JWT Invalid"
        })
        self.assertEqual(response.status_code, 401)

        page_column_names = ["id", "uuid", "user_id", "version", "children", "parent_uuid", "properties", "deleted",
                             "deleted_at", "deleted_by_parent"]
        card_column_names = ["id", "uuid", "user_id", "version", "children", "parent_uuid", "properties",
                             "width", "height", "x_position", "y_position", "deleted", "deleted_at",
                             "deleted_by_parent"]
        block_column_names = ["id", "uuid", "user_id", "version", "properties", "children", "parent_block_uuid",
                              "parent_card_uuid", "deleted", "deleted_at", "deleted_by_parent"]

        page_2 = self.check_db(uuid="page_uuid_2", model="page", column_names=page_column_names)
        card_3 = self.check_db(uuid="card_uuid_3", model="card", column_names=card_column_names)
        block_4 = self.check_db(uuid="block_uuid_4", model="block", column_names=block_column_names)

        self.assertEqual(page_2["deleted"], False)
        self.assertEqual(page_2["deleted_at"], None)
        self.assertEqual(page_2["deleted_by_parent"], False)

        self.assertEqual(card_3["deleted"], True)
        self.assertEqual(card_3["deleted_at"].isoformat(), "2024-10-01T12:00:00+00:00")
        self.assertEqual(card_3["deleted_by_parent"], False)

        self.assertEqual(block_4["deleted"], True)
        self.assertEqual(block_4["deleted_at"].isoformat(), "2024-10-01T12:00:00+00:00")
        self.assertEqual(block_4["deleted_by_parent"], True)

    def test_pass_in_user_id(self):
        payload = {
            "txId": "delete_recursive_id",
            "operations": [{
                "start_table": "page",
                "uuid": "page_uuid_1",
                "deletion_time": "2024-12-01 12:00:00+00:00",
                "type": "delete_recursive",
                "user_id": 1
            }]
        }

        response = self.api_call(user_id=1, payload=payload)

        self.assertEqual(response.json(), {
          "Error": "Error parsing operation"
        })
        self.assertEqual(response.status_code, 404)

        page_column_names = ["id", "uuid", "user_id", "version", "children", "parent_uuid", "properties", "deleted",
                             "deleted_at", "deleted_by_parent"]
        card_column_names = ["id", "uuid", "user_id", "version", "children", "parent_uuid", "properties",
                             "width", "height", "x_position", "y_position", "deleted", "deleted_at",
                             "deleted_by_parent"]
        block_column_names = ["id", "uuid", "user_id", "version", "properties", "children", "parent_block_uuid",
                              "parent_card_uuid", "deleted", "deleted_at", "deleted_by_parent"]

        page_2 = self.check_db(uuid="page_uuid_2", model="page", column_names=page_column_names)
        card_3 = self.check_db(uuid="card_uuid_3", model="card", column_names=card_column_names)
        block_4 = self.check_db(uuid="block_uuid_4", model="block", column_names=block_column_names)

        self.assertEqual(page_2["deleted"], False)
        self.assertEqual(page_2["deleted_at"], None)
        self.assertEqual(page_2["deleted_by_parent"], False)

        self.assertEqual(card_3["deleted"], True)
        self.assertEqual(card_3["deleted_at"].isoformat(), "2024-10-01T12:00:00+00:00")
        self.assertEqual(card_3["deleted_by_parent"], False)

        self.assertEqual(block_4["deleted"], True)
        self.assertEqual(block_4["deleted_at"].isoformat(), "2024-10-01T12:00:00+00:00")
        self.assertEqual(block_4["deleted_by_parent"], True)

    def test_wrong_start_table(self):
        payload = {
            "txId": "delete_recursive_id",
            "operations": [{
                "start_table": "pagee",
                "uuid": "page_uuid_1",
                "deletion_time": "2024-12-01 12:00:00+00:00",
                "type": "delete_recursive",
            }]
        }

        response = self.api_call(user_id=1, payload=payload)

        self.assertEqual(response.json(), {
          "Message": "'pagee' is not a valid table type.",
          "Error": "Bad Request"
        })
        self.assertEqual(response.status_code, 500)

        page_column_names = ["id", "uuid", "user_id", "version", "children", "parent_uuid", "properties", "deleted",
                             "deleted_at", "deleted_by_parent"]
        card_column_names = ["id", "uuid", "user_id", "version", "children", "parent_uuid", "properties",
                             "width", "height", "x_position", "y_position", "deleted", "deleted_at",
                             "deleted_by_parent"]
        block_column_names = ["id", "uuid", "user_id", "version", "properties", "children", "parent_block_uuid",
                              "parent_card_uuid", "deleted", "deleted_at", "deleted_by_parent"]

        page_2 = self.check_db(uuid="page_uuid_2", model="page", column_names=page_column_names)
        card_3 = self.check_db(uuid="card_uuid_3", model="card", column_names=card_column_names)
        block_4 = self.check_db(uuid="block_uuid_4", model="block", column_names=block_column_names)

        self.assertEqual(page_2["deleted"], False)
        self.assertEqual(page_2["deleted_at"], None)
        self.assertEqual(page_2["deleted_by_parent"], False)

        self.assertEqual(card_3["deleted"], True)
        self.assertEqual(card_3["deleted_at"].isoformat(), "2024-10-01T12:00:00+00:00")
        self.assertEqual(card_3["deleted_by_parent"], False)

        self.assertEqual(block_4["deleted"], True)
        self.assertEqual(block_4["deleted_at"].isoformat(), "2024-10-01T12:00:00+00:00")
        self.assertEqual(block_4["deleted_by_parent"], True)

    def test_wrong_uuid(self):
        payload = {
            "txId": "delete_recursive_id",
            "operations": [{
                "start_table": "page",
                "uuid": "page_uuid_8",
                "deletion_time": "2024-12-01 12:00:00+00:00",
                "type": "delete_recursive",
            }]
        }

        response = self.api_call(user_id=1, payload=payload)

        self.assertEqual(response.json(), {
          "Error": "Internal Server Error",
          "Message": "No row was found when one was required"
        })
        self.assertEqual(response.status_code, 500)

        page_column_names = ["id", "uuid", "user_id", "version", "children", "parent_uuid", "properties", "deleted",
                             "deleted_at", "deleted_by_parent"]
        card_column_names = ["id", "uuid", "user_id", "version", "children", "parent_uuid", "properties",
                             "width", "height", "x_position", "y_position", "deleted", "deleted_at",
                             "deleted_by_parent"]
        block_column_names = ["id", "uuid", "user_id", "version", "properties", "children", "parent_block_uuid",
                              "parent_card_uuid", "deleted", "deleted_at", "deleted_by_parent"]

        page_2 = self.check_db(uuid="page_uuid_2", model="page", column_names=page_column_names)
        card_3 = self.check_db(uuid="card_uuid_3", model="card", column_names=card_column_names)
        block_4 = self.check_db(uuid="block_uuid_4", model="block", column_names=block_column_names)

        self.assertEqual(page_2["deleted"], False)
        self.assertEqual(page_2["deleted_at"], None)
        self.assertEqual(page_2["deleted_by_parent"], False)

        self.assertEqual(card_3["deleted"], True)
        self.assertEqual(card_3["deleted_at"].isoformat(), "2024-10-01T12:00:00+00:00")
        self.assertEqual(card_3["deleted_by_parent"], False)

        self.assertEqual(block_4["deleted"], True)
        self.assertEqual(block_4["deleted_at"].isoformat(), "2024-10-01T12:00:00+00:00")
        self.assertEqual(block_4["deleted_by_parent"], True)

    def test_wrong_type(self):
        payload = {
            "txId": "delete_recursive_id",
            "operations": [{
                "start_table": "page",
                "uuid": "page_uuid_1",
                "deletion_time": "2024-12-01 12:00:00+00:00",
                "type": "delete_recursivee",
            }]
        }

        response = self.api_call(user_id=1, payload=payload)

        self.assertEqual(response.json(), {
          "Error": "Error parsing operation"
        })
        self.assertEqual(response.status_code, 404)

        page_column_names = ["id", "uuid", "user_id", "version", "children", "parent_uuid", "properties", "deleted",
                             "deleted_at", "deleted_by_parent"]
        card_column_names = ["id", "uuid", "user_id", "version", "children", "parent_uuid", "properties",
                             "width", "height", "x_position", "y_position", "deleted", "deleted_at",
                             "deleted_by_parent"]
        block_column_names = ["id", "uuid", "user_id", "version", "properties", "children", "parent_block_uuid",
                              "parent_card_uuid", "deleted", "deleted_at", "deleted_by_parent"]

        page_2 = self.check_db(uuid="page_uuid_2", model="page", column_names=page_column_names)
        card_3 = self.check_db(uuid="card_uuid_3", model="card", column_names=card_column_names)
        block_4 = self.check_db(uuid="block_uuid_4", model="block", column_names=block_column_names)

        self.assertEqual(page_2["deleted"], False)
        self.assertEqual(page_2["deleted_at"], None)
        self.assertEqual(page_2["deleted_by_parent"], False)

        self.assertEqual(card_3["deleted"], True)
        self.assertEqual(card_3["deleted_at"].isoformat(), "2024-10-01T12:00:00+00:00")
        self.assertEqual(card_3["deleted_by_parent"], False)

        self.assertEqual(block_4["deleted"], True)
        self.assertEqual(block_4["deleted_at"].isoformat(), "2024-10-01T12:00:00+00:00")
        self.assertEqual(block_4["deleted_by_parent"], True)

    def test_wrong_user(self):
        payload = {
            "txId": "delete_recursive_id",
            "operations": [{
                "start_table": "page",
                "uuid": "page_uuid_1",
                "deletion_time": "2024-12-01 12:00:00+00:00",
                "type": "delete_recursive",
            }]
        }

        response = self.api_call(user_id=2, payload=payload)

        self.assertEqual(response.json(), {
          "Error": "Internal Server Error",
          "Message": "No row was found when one was required"
        })
        self.assertEqual(response.status_code, 500)

        page_column_names = ["id", "uuid", "user_id", "version", "children", "parent_uuid", "properties", "deleted",
                             "deleted_at", "deleted_by_parent"]
        card_column_names = ["id", "uuid", "user_id", "version", "children", "parent_uuid", "properties",
                             "width", "height", "x_position", "y_position", "deleted", "deleted_at",
                             "deleted_by_parent"]
        block_column_names = ["id", "uuid", "user_id", "version", "properties", "children", "parent_block_uuid",
                              "parent_card_uuid", "deleted", "deleted_at", "deleted_by_parent"]

        page_2 = self.check_db(uuid="page_uuid_2", model="page", column_names=page_column_names)
        card_3 = self.check_db(uuid="card_uuid_3", model="card", column_names=card_column_names)
        block_4 = self.check_db(uuid="block_uuid_4", model="block", column_names=block_column_names)

        self.assertEqual(page_2["deleted"], False)
        self.assertEqual(page_2["deleted_at"], None)
        self.assertEqual(page_2["deleted_by_parent"], False)

        self.assertEqual(card_3["deleted"], True)
        self.assertEqual(card_3["deleted_at"].isoformat(), "2024-10-01T12:00:00+00:00")
        self.assertEqual(card_3["deleted_by_parent"], False)

        self.assertEqual(block_4["deleted"], True)
        self.assertEqual(block_4["deleted_at"].isoformat(), "2024-10-01T12:00:00+00:00")
        self.assertEqual(block_4["deleted_by_parent"], True)

    def test_deletion_time_not_utc(self):
        payload = {
            "txId": "delete_recursive_id",
            "operations": [{
                "start_table": "page",
                "uuid": "page_uuid_1",
                "deletion_time": "2024-12-01 12:00:00",
                "type": "delete_recursive",
            }]
        }

        response = self.api_call(user_id=2, payload=payload)

        self.assertEqual(response.json(), {'Error': 'Error parsing operation'})
        self.assertEqual(response.status_code, 404)

        page_column_names = ["id", "uuid", "user_id", "version", "children", "parent_uuid", "properties", "deleted",
                             "deleted_at", "deleted_by_parent"]
        card_column_names = ["id", "uuid", "user_id", "version", "children", "parent_uuid", "properties",
                             "width", "height", "x_position", "y_position", "deleted", "deleted_at",
                             "deleted_by_parent"]
        block_column_names = ["id", "uuid", "user_id", "version", "properties", "children", "parent_block_uuid",
                              "parent_card_uuid", "deleted", "deleted_at", "deleted_by_parent"]

        page_2 = self.check_db(uuid="page_uuid_2", model="page", column_names=page_column_names)
        card_3 = self.check_db(uuid="card_uuid_3", model="card", column_names=card_column_names)
        block_4 = self.check_db(uuid="block_uuid_4", model="block", column_names=block_column_names)

        self.assertEqual(page_2["deleted"], False)
        self.assertEqual(page_2["deleted_at"], None)
        self.assertEqual(page_2["deleted_by_parent"], False)

        self.assertEqual(card_3["deleted"], True)
        self.assertEqual(card_3["deleted_at"].isoformat(), "2024-10-01T12:00:00+00:00")
        self.assertEqual(card_3["deleted_by_parent"], False)

        self.assertEqual(block_4["deleted"], True)
        self.assertEqual(block_4["deleted_at"].isoformat(), "2024-10-01T12:00:00+00:00")
        self.assertEqual(block_4["deleted_by_parent"], True)


if __name__ == '__main__':
    main()
