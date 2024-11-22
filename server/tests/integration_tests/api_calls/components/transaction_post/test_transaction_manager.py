import json
from unittest import TestCase, main
import requests
from typing import Any
from unittest.mock import patch
import threading
import time
import logging

from server.tests.integration_tests.jwt_engine import generate_test_token, generate_test_token_expired
from server.tests.integration_tests.routing import ApiCallsSql
from server.tests.integration_tests.urls import URLs
from server.tests.integration_tests.utils.sql_db_transaction import prime_database
from sqlalchemy.sql import text
from server.tests.integration_tests.test_db.test_db_engine import test_dal
from server.src.data_layer.models.helper_functions.components.core_models.base_dal import BaseComponentsDAL


class TestTransactionManager(TestCase):

    def setUp(self) -> None:
        prime_database(route=ApiCallsSql.COMPONENTS, sql_file="core_components.sql")

        self.success_payload = {
            "txId": "transaction_manager_id",
            "operations": [{
                "child": {
                    "table": "block",
                    "uuid": "block_uuid_6",
                    "child": {
                        "uuid": "block_uuid_6",
                        "parent_card_uuid": "card_uuid_1",
                        "properties": {
                            "type": "paragraph",
                            "properties": {
                                "rich_text": {
                                    "rich_text_type": "text",
                                    "text": {
                                        "content": "Paragraph Block Content"
                                    },
                                    "annotations": {
                                        "bold": False,
                                        "italics": True,
                                        "underline": False,
                                        "text_size": 12
                                    }
                                }
                            }
                        }
                    }
                },
                "parent": {
                    "table": "card",
                    "uuid": "card_uuid_1",
                    "key": ["children"],
                    "value": "block_uuid_6",
                    "where": "append",
                    "type": "list_insert"
                },
                "type": "create"
            },
                {
                    "table": "block",
                    "uuid": "block_uuid_1",
                    "key": ["properties", "properties", "rich_text", "text", "content"],
                    "value": "test_block_content",
                    "type": "set"
                }]
        }

    @staticmethod
    def generate_jwt(user_id) -> str:
        return generate_test_token(user_id=user_id)

    @classmethod
    def api_call(cls, user_id: int, payload: dict[Any, Any]) -> requests.Response:
        headers = {
            'Content-Type': 'application/json',
            'token': cls.generate_jwt(user_id=user_id)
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

    def test_both_transactions_success(self):
        expected = {
            "txId": "transaction_manager_id",
            "success": True
        }

        response = self.api_call(user_id=1, payload=self.success_payload)
        self.assertEqual(response.json(), expected)
        self.assertEqual(response.status_code, 201)

        column_names = ["id", "uuid", "user_id", "version", "properties", "children", "parent_block_uuid",
                        "parent_card_uuid", "deleted", "deleted_at", "deleted_by_parent"]
        db_result = self.check_db(uuid="block_uuid_6", model="block", column_names=column_names)
        self.assertEqual(db_result["uuid"], "block_uuid_6")
        self.assertEqual(db_result["children"], [])
        self.assertEqual(db_result["version"], 0)

        column_names = ["id", "uuid", "user_id", "version", "children", "parent_uuid", "properties",
                        "width", "height", "x_position", "y_position", "deleted", "deleted_at",
                        "deleted_by_parent"]
        db_result = self.check_db(uuid="card_uuid_1", model="card", column_names=column_names)
        self.assertEqual(db_result["children"], ['block_uuid_1', 'block_uuid_2', 'block_uuid_6'])
        self.assertEqual(db_result["version"], 1)

        column_names = ["id", "uuid", "user_id", "version", "properties", "children", "parent_block_uuid",
                        "parent_card_uuid", "deleted", "deleted_at", "deleted_by_parent"]
        outcome = self.check_db(uuid="block_uuid_1", model="block", column_names=column_names)
        self.assertEqual(outcome["properties"]["properties"]["rich_text"]["text"]["content"], "test_block_content")
        self.assertEqual(outcome["version"], 1)

    def test_second_operation_fail(self):
        self.success_payload["operations"][1]["table"] = "blockk"

        response = self.api_call(user_id=1, payload=self.success_payload)
        self.assertEqual(response.json(), {
            "Message": "'blockk' is not a valid table type.",
            "Error": "Bad Request"
        })
        self.assertEqual(response.status_code, 500)

        self.check_not_in_db(uuid="block_uuid_6", model="block")
        column_names = ["id", "uuid", "user_id", "version", "children", "parent_uuid", "properties",
                        "width", "height", "x_position", "y_position", "deleted", "deleted_at",
                        "deleted_by_parent"]
        db_result = self.check_db(uuid="card_uuid_1", model="card", column_names=column_names)
        self.assertEqual(db_result["children"], ['block_uuid_1', 'block_uuid_2'])

    def test_wrong_transaction(self):
        self.success_payload["txId"] = 1

        response = self.api_call(user_id=1, payload=self.success_payload)
        self.assertEqual(response.json(), {
            "Error": "Error parsing transaction"
        })
        self.assertEqual(response.status_code, 404)

        self.check_not_in_db(uuid="block_uuid_6", model="block")
        column_names = ["id", "uuid", "user_id", "version", "children", "parent_uuid", "properties",
                        "width", "height", "x_position", "y_position", "deleted", "deleted_at",
                        "deleted_by_parent"]
        db_result = self.check_db(uuid="card_uuid_1", model="card", column_names=column_names)
        self.assertEqual(db_result["children"], ['block_uuid_1', 'block_uuid_2'])

    # def test_version_checks(self):
    #     del self.success_payload["operations"][0]
    #
    #     def concurrent_update():
    #         time.sleep(0.1)  # Allow transaction to start
    #         with test_dal.engine.connect() as conn:
    #             conn.execute(
    #                 text('UPDATE block SET version = version + 1 WHERE uuid = :uuid'),
    #                 {'uuid': 'block_uuid_1'}
    #             )
    #             conn.commit()
    #
    #             # sql_query = text(f'SELECT * FROM block WHERE uuid = :uuid;')
    #             # params = {"uuid": "block_uuid_1"}
    #             #
    #             # result = conn.execute(sql_query, params)
    #             # outcome = result.fetchone()
    #             # print(outcome)
    #
    #     threading.Thread(target=concurrent_update).start()
    #
    #     original_update = BaseComponentsDAL.update_from_record_map
    #
    #     # Patch method to introduce a delay for simulating concurrency
    #     @patch.object(BaseComponentsDAL, 'update_from_record_map')
    #     def mock_dal(mock_update):
    #         def delayed_update(self, record_map, version_pre_change, return_get=True, set_to_none=None):
    #             logging.debug("delayed_update called for uuid: %s", record_map.schema.uuid)
    #             time.sleep(0.5)  # Delay to allow concurrent update
    #             return original_update(self, record_map, version_pre_change, return_get=return_get,
    #                                    set_to_none=set_to_none)
    #
    #         mock_update.side_effect = delayed_update
    #         return self.api_call(user_id=1, payload=self.success_payload)
    #
    #     response = mock_dal()
    #
    #     # Assertions
    #     print(response.json())
    #     db_result = self.check_db(
    #         uuid="block_uuid_1",
    #         model="block",
    #         column_names=["version"]
    #     )
    #     self.assertEqual(db_result["version"], 1)
    #
    #     self.assertEqual(response.status_code, 409)
    #     self.assertEqual(response.json(), expected_response)
    #
    #     db_result = self.check_db(
    #         uuid="block_uuid_1",
    #         model="block",
    #         column_names=["version"]
    #     )
    #     self.assertEqual(db_result["version"], 1)
