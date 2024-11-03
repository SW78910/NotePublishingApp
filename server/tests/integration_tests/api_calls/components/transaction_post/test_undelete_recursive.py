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

    def test_undelete_recursive_success(self):
        expected = [
          {
            "test_operation_id": True
          }
        ]

        payload = [{
            "operation_id": "test_operation_id",
            "start_table": "space",
            "uuid": "space_uuid_2",
            "type": "undelete_recursive"
        }]

        response = self.api_call(user_id=1, payload=payload)
        self.assertEqual(response.json(), expected)
        self.assertEqual(response.status_code, 201)

        space_column_names = ["id", "uuid", "user_id", "children", "parent_uuid", "properties", "deleted",
                              "deleted_at", "deleted_by_parent"]
        page_column_names = ["id", "uuid", "user_id", "children", "parent_uuid", "properties", "deleted",
                             "deleted_at", "deleted_by_parent"]
        card_column_names = ["id", "uuid", "user_id", "children", "parent_uuid", "properties",
                             "width", "height", "x_position", "y_position", "deleted", "deleted_at",
                             "deleted_by_parent"]
        block_column_names = ["id", "uuid", "user_id", "properties", "children", "parent_block_uuid",
                              "parent_card_uuid", "deleted", "deleted_at", "deleted_by_parent"]

        space = self.check_db(uuid="space_uuid_2", model="space", column_names=space_column_names)
        page = self.check_db(uuid="page_uuid_3", model="page", column_names=page_column_names)
        card_4 = self.check_db(uuid="card_uuid_4", model="card", column_names=card_column_names)
        card_5 = self.check_db(uuid="card_uuid_5", model="card", column_names=card_column_names)
        block = self.check_db(uuid="block_uuid_5", model="block", column_names=block_column_names)

        self.assertEqual(space["deleted"], False)
        self.assertEqual(space["deleted_at"], None)
        self.assertEqual(space["deleted_by_parent"], False)

        self.assertEqual(page["deleted"], False)
        self.assertEqual(page["deleted_at"], None)
        self.assertEqual(page["deleted_by_parent"], False)

        self.assertEqual(card_4["deleted"], False)
        self.assertEqual(card_4["deleted_at"], None)
        self.assertEqual(card_4["deleted_by_parent"], False)

        self.assertEqual(card_5["deleted"], True)
        self.assertNotEqual(card_5["deleted_at"], None)
        self.assertEqual(card_5["deleted_by_parent"], False)

        self.assertEqual(block["deleted"], True)
        self.assertNotEqual(block["deleted_at"], None)
        self.assertEqual(block["deleted_by_parent"], True)

    def test_root_not_dbp_false(self):
        payload = [{
            "operation_id": "test_operation_id",
            "start_table": "page",
            "uuid": "page_uuid_3",
            "type": "undelete_recursive",
        }]

        response = self.api_call(user_id=1, payload=payload)
        self.assertEqual(response.json(), {
          "Message": "Root node to undelete must have deleted by parent as False.",
          "error": "Bad Request"
        })
        self.assertEqual(response.status_code, 500)

        space_column_names = ["id", "uuid", "user_id", "children", "parent_uuid", "properties", "deleted",
                              "deleted_at", "deleted_by_parent"]
        page_column_names = ["id", "uuid", "user_id", "children", "parent_uuid", "properties", "deleted",
                             "deleted_at", "deleted_by_parent"]
        card_column_names = ["id", "uuid", "user_id", "children", "parent_uuid", "properties",
                             "width", "height", "x_position", "y_position", "deleted", "deleted_at",
                             "deleted_by_parent"]
        block_column_names = ["id", "uuid", "user_id", "properties", "children", "parent_block_uuid",
                              "parent_card_uuid", "deleted", "deleted_at", "deleted_by_parent"]

        space = self.check_db(uuid="space_uuid_2", model="space", column_names=space_column_names)
        page = self.check_db(uuid="page_uuid_3", model="page", column_names=page_column_names)
        card_4 = self.check_db(uuid="card_uuid_4", model="card", column_names=card_column_names)
        card_5 = self.check_db(uuid="card_uuid_5", model="card", column_names=card_column_names)
        block = self.check_db(uuid="block_uuid_5", model="block", column_names=block_column_names)

        self.assertEqual(space["deleted"], True)
        self.assertNotEqual(space["deleted_at"], None)
        self.assertEqual(space["deleted_by_parent"], False)

        self.assertEqual(page["deleted"], True)
        self.assertNotEqual(page["deleted_at"], None)
        self.assertEqual(page["deleted_by_parent"], True)

        self.assertEqual(card_4["deleted"], True)
        self.assertNotEqual(card_4["deleted_at"], None)
        self.assertEqual(card_4["deleted_by_parent"], True)

        self.assertEqual(card_5["deleted"], True)
        self.assertNotEqual(card_5["deleted_at"], None)
        self.assertEqual(card_5["deleted_by_parent"], False)

        self.assertEqual(block["deleted"], True)
        self.assertNotEqual(block["deleted_at"], None)
        self.assertEqual(block["deleted_by_parent"], True)

    def test_del_something_non_del(self):
        payload = [{
            "operation_id": "test_operation_id",
            "start_table": "space",
            "uuid": "space_uuid_1",
            "type": "undelete_recursive",
        }]

        response = self.api_call(user_id=1, payload=payload)
        self.assertEqual(response.json(), {
          "Message": "Error while undeleting record map tree - Record Map with uuid - space_uuid_1 in tree isn't deleted.",
          "error": "Bad Request"
        })
        self.assertEqual(response.status_code, 500)

        space_column_names = ["id", "uuid", "user_id", "children", "parent_uuid", "properties", "deleted",
                              "deleted_at", "deleted_by_parent"]
        page_column_names = ["id", "uuid", "user_id", "children", "parent_uuid", "properties", "deleted",
                             "deleted_at", "deleted_by_parent"]
        card_column_names = ["id", "uuid", "user_id", "children", "parent_uuid", "properties",
                             "width", "height", "x_position", "y_position", "deleted", "deleted_at",
                             "deleted_by_parent"]
        block_column_names = ["id", "uuid", "user_id", "properties", "children", "parent_block_uuid",
                              "parent_card_uuid", "deleted", "deleted_at", "deleted_by_parent"]

        space = self.check_db(uuid="space_uuid_2", model="space", column_names=space_column_names)
        page = self.check_db(uuid="page_uuid_3", model="page", column_names=page_column_names)
        card_4 = self.check_db(uuid="card_uuid_4", model="card", column_names=card_column_names)
        card_5 = self.check_db(uuid="card_uuid_5", model="card", column_names=card_column_names)
        block = self.check_db(uuid="block_uuid_5", model="block", column_names=block_column_names)

        self.assertEqual(space["deleted"], True)
        self.assertNotEqual(space["deleted_at"], None)
        self.assertEqual(space["deleted_by_parent"], False)

        self.assertEqual(page["deleted"], True)
        self.assertNotEqual(page["deleted_at"], None)
        self.assertEqual(page["deleted_by_parent"], True)

        self.assertEqual(card_4["deleted"], True)
        self.assertNotEqual(card_4["deleted_at"], None)
        self.assertEqual(card_4["deleted_by_parent"], True)

        self.assertEqual(card_5["deleted"], True)
        self.assertNotEqual(card_5["deleted_at"], None)
        self.assertEqual(card_5["deleted_by_parent"], False)

        self.assertEqual(block["deleted"], True)
        self.assertNotEqual(block["deleted_at"], None)
        self.assertEqual(block["deleted_by_parent"], True)

    def test_jwt_expired(self):
        payload = [{
            "operation_id": "test_operation_id",
            "start_table": "space",
            "uuid": "space_uuid_2",
            "type": "undelete_recursive",
        }]

        response = self.api_call(user_id=1, payload=payload, expired_jwt=True)
        self.assertEqual(response.json(), {
            "Error": "JWT Invalid"
        })
        self.assertEqual(response.status_code, 401)

        space_column_names = ["id", "uuid", "user_id", "children", "parent_uuid", "properties", "deleted",
                              "deleted_at", "deleted_by_parent"]
        page_column_names = ["id", "uuid", "user_id", "children", "parent_uuid", "properties", "deleted",
                             "deleted_at", "deleted_by_parent"]
        card_column_names = ["id", "uuid", "user_id", "children", "parent_uuid", "properties",
                             "width", "height", "x_position", "y_position", "deleted", "deleted_at",
                             "deleted_by_parent"]
        block_column_names = ["id", "uuid", "user_id", "properties", "children", "parent_block_uuid",
                              "parent_card_uuid", "deleted", "deleted_at", "deleted_by_parent"]

        space = self.check_db(uuid="space_uuid_2", model="space", column_names=space_column_names)
        page = self.check_db(uuid="page_uuid_3", model="page", column_names=page_column_names)
        card_4 = self.check_db(uuid="card_uuid_4", model="card", column_names=card_column_names)
        card_5 = self.check_db(uuid="card_uuid_5", model="card", column_names=card_column_names)
        block = self.check_db(uuid="block_uuid_5", model="block", column_names=block_column_names)

        self.assertEqual(space["deleted"], True)
        self.assertNotEqual(space["deleted_at"], None)
        self.assertEqual(space["deleted_by_parent"], False)

        self.assertEqual(page["deleted"], True)
        self.assertNotEqual(page["deleted_at"], None)
        self.assertEqual(page["deleted_by_parent"], True)

        self.assertEqual(card_4["deleted"], True)
        self.assertNotEqual(card_4["deleted_at"], None)
        self.assertEqual(card_4["deleted_by_parent"], True)

        self.assertEqual(card_5["deleted"], True)
        self.assertNotEqual(card_5["deleted_at"], None)
        self.assertEqual(card_5["deleted_by_parent"], False)

        self.assertEqual(block["deleted"], True)
        self.assertNotEqual(block["deleted_at"], None)
        self.assertEqual(block["deleted_by_parent"], True)

    def test_pass_in_user_id(self):
        payload = [{
            "operation_id": "test_operation_id",
            "start_table": "space",
            "uuid": "space_uuid_2",
            "type": "undelete_recursive",
            "user_id": 1
        }]

        response = self.api_call(user_id=1, payload=payload)
        self.assertEqual(response.json(), {
          "Error": "Error parsing operation"
        })
        self.assertEqual(response.status_code, 404)

        space_column_names = ["id", "uuid", "user_id", "children", "parent_uuid", "properties", "deleted",
                              "deleted_at", "deleted_by_parent"]
        page_column_names = ["id", "uuid", "user_id", "children", "parent_uuid", "properties", "deleted",
                             "deleted_at", "deleted_by_parent"]
        card_column_names = ["id", "uuid", "user_id", "children", "parent_uuid", "properties",
                             "width", "height", "x_position", "y_position", "deleted", "deleted_at",
                             "deleted_by_parent"]
        block_column_names = ["id", "uuid", "user_id", "properties", "children", "parent_block_uuid",
                              "parent_card_uuid", "deleted", "deleted_at", "deleted_by_parent"]

        space = self.check_db(uuid="space_uuid_2", model="space", column_names=space_column_names)
        page = self.check_db(uuid="page_uuid_3", model="page", column_names=page_column_names)
        card_4 = self.check_db(uuid="card_uuid_4", model="card", column_names=card_column_names)
        card_5 = self.check_db(uuid="card_uuid_5", model="card", column_names=card_column_names)
        block = self.check_db(uuid="block_uuid_5", model="block", column_names=block_column_names)

        self.assertEqual(space["deleted"], True)
        self.assertNotEqual(space["deleted_at"], None)
        self.assertEqual(space["deleted_by_parent"], False)

        self.assertEqual(page["deleted"], True)
        self.assertNotEqual(page["deleted_at"], None)
        self.assertEqual(page["deleted_by_parent"], True)

        self.assertEqual(card_4["deleted"], True)
        self.assertNotEqual(card_4["deleted_at"], None)
        self.assertEqual(card_4["deleted_by_parent"], True)

        self.assertEqual(card_5["deleted"], True)
        self.assertNotEqual(card_5["deleted_at"], None)
        self.assertEqual(card_5["deleted_by_parent"], False)

        self.assertEqual(block["deleted"], True)
        self.assertNotEqual(block["deleted_at"], None)
        self.assertEqual(block["deleted_by_parent"], True)

    def test_wrong_start_table(self):
        payload = [{
            "operation_id": "test_operation_id",
            "start_table": "spacee",
            "uuid": "space_uuid_2",
            "type": "undelete_recursive",
        }]

        response = self.api_call(user_id=1, payload=payload)

        self.assertEqual(response.json(), {
          "Message": "'spacee' is not a valid table type.",
          "error": "Bad Request"
        })
        self.assertEqual(response.status_code, 500)

        space_column_names = ["id", "uuid", "user_id", "children", "parent_uuid", "properties", "deleted",
                              "deleted_at", "deleted_by_parent"]
        page_column_names = ["id", "uuid", "user_id", "children", "parent_uuid", "properties", "deleted",
                             "deleted_at", "deleted_by_parent"]
        card_column_names = ["id", "uuid", "user_id", "children", "parent_uuid", "properties",
                             "width", "height", "x_position", "y_position", "deleted", "deleted_at",
                             "deleted_by_parent"]
        block_column_names = ["id", "uuid", "user_id", "properties", "children", "parent_block_uuid",
                              "parent_card_uuid", "deleted", "deleted_at", "deleted_by_parent"]

        space = self.check_db(uuid="space_uuid_2", model="space", column_names=space_column_names)
        page = self.check_db(uuid="page_uuid_3", model="page", column_names=page_column_names)
        card_4 = self.check_db(uuid="card_uuid_4", model="card", column_names=card_column_names)
        card_5 = self.check_db(uuid="card_uuid_5", model="card", column_names=card_column_names)
        block = self.check_db(uuid="block_uuid_5", model="block", column_names=block_column_names)

        self.assertEqual(space["deleted"], True)
        self.assertNotEqual(space["deleted_at"], None)
        self.assertEqual(space["deleted_by_parent"], False)

        self.assertEqual(page["deleted"], True)
        self.assertNotEqual(page["deleted_at"], None)
        self.assertEqual(page["deleted_by_parent"], True)

        self.assertEqual(card_4["deleted"], True)
        self.assertNotEqual(card_4["deleted_at"], None)
        self.assertEqual(card_4["deleted_by_parent"], True)

        self.assertEqual(card_5["deleted"], True)
        self.assertNotEqual(card_5["deleted_at"], None)
        self.assertEqual(card_5["deleted_by_parent"], False)

        self.assertEqual(block["deleted"], True)
        self.assertNotEqual(block["deleted_at"], None)
        self.assertEqual(block["deleted_by_parent"], True)

    def test_wrong_uuid(self):
        payload = [{
            "operation_id": "test_operation_id",
            "start_table": "space",
            "uuid": "space_uuid_6",
            "type": "undelete_recursive",
        }]

        response = self.api_call(user_id=1, payload=payload)

        self.assertEqual(response.json(), {
          "Error": "Internal Server Error",
          "Message": "No row was found when one was required"
        })
        self.assertEqual(response.status_code, 500)

        space_column_names = ["id", "uuid", "user_id", "children", "parent_uuid", "properties", "deleted",
                              "deleted_at", "deleted_by_parent"]
        page_column_names = ["id", "uuid", "user_id", "children", "parent_uuid", "properties", "deleted",
                             "deleted_at", "deleted_by_parent"]
        card_column_names = ["id", "uuid", "user_id", "children", "parent_uuid", "properties",
                             "width", "height", "x_position", "y_position", "deleted", "deleted_at",
                             "deleted_by_parent"]
        block_column_names = ["id", "uuid", "user_id", "properties", "children", "parent_block_uuid",
                              "parent_card_uuid", "deleted", "deleted_at", "deleted_by_parent"]

        space = self.check_db(uuid="space_uuid_2", model="space", column_names=space_column_names)
        page = self.check_db(uuid="page_uuid_3", model="page", column_names=page_column_names)
        card_4 = self.check_db(uuid="card_uuid_4", model="card", column_names=card_column_names)
        card_5 = self.check_db(uuid="card_uuid_5", model="card", column_names=card_column_names)
        block = self.check_db(uuid="block_uuid_5", model="block", column_names=block_column_names)

        self.assertEqual(space["deleted"], True)
        self.assertNotEqual(space["deleted_at"], None)
        self.assertEqual(space["deleted_by_parent"], False)

        self.assertEqual(page["deleted"], True)
        self.assertNotEqual(page["deleted_at"], None)
        self.assertEqual(page["deleted_by_parent"], True)

        self.assertEqual(card_4["deleted"], True)
        self.assertNotEqual(card_4["deleted_at"], None)
        self.assertEqual(card_4["deleted_by_parent"], True)

        self.assertEqual(card_5["deleted"], True)
        self.assertNotEqual(card_5["deleted_at"], None)
        self.assertEqual(card_5["deleted_by_parent"], False)

        self.assertEqual(block["deleted"], True)
        self.assertNotEqual(block["deleted_at"], None)
        self.assertEqual(block["deleted_by_parent"], True)

    def test_wrong_type(self):
        payload = [{
            "operation_id": "test_operation_id",
            "start_table": "space",
            "uuid": "space_uuid_6",
            "type": "undelete_recursivee",
        }]

        response = self.api_call(user_id=1, payload=payload)
        self.assertEqual(response.json(), {
          "Error": "Error parsing operation"
        })
        self.assertEqual(response.status_code, 404)

        space_column_names = ["id", "uuid", "user_id", "children", "parent_uuid", "properties", "deleted",
                              "deleted_at", "deleted_by_parent"]
        page_column_names = ["id", "uuid", "user_id", "children", "parent_uuid", "properties", "deleted",
                             "deleted_at", "deleted_by_parent"]
        card_column_names = ["id", "uuid", "user_id", "children", "parent_uuid", "properties",
                             "width", "height", "x_position", "y_position", "deleted", "deleted_at",
                             "deleted_by_parent"]
        block_column_names = ["id", "uuid", "user_id", "properties", "children", "parent_block_uuid",
                              "parent_card_uuid", "deleted", "deleted_at", "deleted_by_parent"]

        space = self.check_db(uuid="space_uuid_2", model="space", column_names=space_column_names)
        page = self.check_db(uuid="page_uuid_3", model="page", column_names=page_column_names)
        card_4 = self.check_db(uuid="card_uuid_4", model="card", column_names=card_column_names)
        card_5 = self.check_db(uuid="card_uuid_5", model="card", column_names=card_column_names)
        block = self.check_db(uuid="block_uuid_5", model="block", column_names=block_column_names)

        self.assertEqual(space["deleted"], True)
        self.assertNotEqual(space["deleted_at"], None)
        self.assertEqual(space["deleted_by_parent"], False)

        self.assertEqual(page["deleted"], True)
        self.assertNotEqual(page["deleted_at"], None)
        self.assertEqual(page["deleted_by_parent"], True)

        self.assertEqual(card_4["deleted"], True)
        self.assertNotEqual(card_4["deleted_at"], None)
        self.assertEqual(card_4["deleted_by_parent"], True)

        self.assertEqual(card_5["deleted"], True)
        self.assertNotEqual(card_5["deleted_at"], None)
        self.assertEqual(card_5["deleted_by_parent"], False)

        self.assertEqual(block["deleted"], True)
        self.assertNotEqual(block["deleted_at"], None)
        self.assertEqual(block["deleted_by_parent"], True)

    def test_wrong_user(self):
        payload = [{
            "operation_id": "test_operation_id",
            "start_table": "space",
            "uuid": "space_uuid_2",
            "type": "undelete_recursive",
        }]

        response = self.api_call(user_id=2, payload=payload)

        self.assertEqual(response.json(), {
          "Error": "Internal Server Error",
          "Message": "No row was found when one was required"
        })
        self.assertEqual(response.status_code, 500)

        space_column_names = ["id", "uuid", "user_id", "children", "parent_uuid", "properties", "deleted",
                              "deleted_at", "deleted_by_parent"]
        page_column_names = ["id", "uuid", "user_id", "children", "parent_uuid", "properties", "deleted",
                             "deleted_at", "deleted_by_parent"]
        card_column_names = ["id", "uuid", "user_id", "children", "parent_uuid", "properties",
                             "width", "height", "x_position", "y_position", "deleted", "deleted_at",
                             "deleted_by_parent"]
        block_column_names = ["id", "uuid", "user_id", "properties", "children", "parent_block_uuid",
                              "parent_card_uuid", "deleted", "deleted_at", "deleted_by_parent"]

        space = self.check_db(uuid="space_uuid_2", model="space", column_names=space_column_names)
        page = self.check_db(uuid="page_uuid_3", model="page", column_names=page_column_names)
        card_4 = self.check_db(uuid="card_uuid_4", model="card", column_names=card_column_names)
        card_5 = self.check_db(uuid="card_uuid_5", model="card", column_names=card_column_names)
        block = self.check_db(uuid="block_uuid_5", model="block", column_names=block_column_names)

        self.assertEqual(space["deleted"], True)
        self.assertNotEqual(space["deleted_at"], None)
        self.assertEqual(space["deleted_by_parent"], False)

        self.assertEqual(page["deleted"], True)
        self.assertNotEqual(page["deleted_at"], None)
        self.assertEqual(page["deleted_by_parent"], True)

        self.assertEqual(card_4["deleted"], True)
        self.assertNotEqual(card_4["deleted_at"], None)
        self.assertEqual(card_4["deleted_by_parent"], True)

        self.assertEqual(card_5["deleted"], True)
        self.assertNotEqual(card_5["deleted_at"], None)
        self.assertEqual(card_5["deleted_by_parent"], False)

        self.assertEqual(block["deleted"], True)
        self.assertNotEqual(block["deleted_at"], None)
        self.assertEqual(block["deleted_by_parent"], True)


if __name__ == '__main__':
    main()
