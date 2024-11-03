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


class TestCreateTransaction(TestCase):

    def setUp(self) -> None:
        prime_database(route=ApiCallsSql.COMPONENTS, sql_file="core_components.sql")

        self.success_space_payload = [{
            "operation_id": "operation_id",
            "child": {
                "table": "space",
                "child": {
                    "uuid": "space_uuid_4",
                    "parent_uuid": "site_uuid_2",
                    "properties": {
                        "title": {
                            "rich_text": {
                                "rich_text_type": "text",
                                "text": {
                                    "content": "My First Space",
                                    "link": None
                                },
                                "annotations": {
                                    "bold": True,
                                    "italics": False,
                                    "underline": False,
                                    "text_size": 32
                                }
                            }
                        }
                    }
                }
            },
            "parent": {
                "table": "site",
                "uuid": "site_uuid_2",
                "key": ["children"],
                "value": "space_uuid_4",
                "where": "append",
                "type": "list_insert"
            },
            "type": "create"
        }]

        self.create_page_operation = [{
            "operation_id": "operation_create_page",
            "child": {
                "table": "page",
                "child": {
                    "uuid": "page_uuid_5",
                    "parent_uuid": "space_uuid_3",
                    "properties": {
                        "title": {
                            "rich_text": {
                                "rich_text_type": "text",
                                "text": {
                                    "content": "Sample Page Title"
                                },
                                "annotations": {
                                    "bold": False,
                                    "italics": False,
                                    "underline": False,
                                    "text_size": 12
                                }
                            }
                        }
                    },
                }
            },
            "parent": {
                "table": "space",
                "uuid": "space_uuid_3",
                "key": ["children"],
                "value": "page_uuid_5",
                "where": "append",
                "type": "list_insert"
            },
            "type": "create"
        }]

        self.create_card_operation = [{
            "operation_id": "operation_create_card",
            "child": {
                "table": "card",
                "child": {
                    "uuid": "card_uuid_6",
                    "parent_uuid": "page_uuid_4",
                    "properties": {
                        "title": {
                            "rich_text": {
                                "rich_text_type": "text",
                                "text": {
                                    "content": "Sample Card Title"
                                },
                                "annotations": {
                                    "bold": False,
                                    "italics": False,
                                    "underline": False,
                                    "text_size": 14
                                }
                            }
                        }
                    },
                    "width": 400,
                    "height": 300,
                    "x_position": 50,
                    "y_position": 75,
                }
            },
            "parent": {
                "table": "page",
                "uuid": "page_uuid_4",
                "key": ["children"],
                "value": "card_uuid_6",
                "where": "append",
                "type": "list_insert"
            },
            "type": "create"
        }]

        self.create_block_operation_parent_card = [
            {
                "operation_id": "operation_create_block_with_card_parent",
                "child": {
                    "table": "block",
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
            }
        ]

        self.create_block_operation_parent_block = [{
                "operation_id": "operation_create_block_with_block_parent",
                "child": {
                    "table": "block",
                    "child": {
                        "uuid": "block_uuid_6",
                        "parent_block_uuid": "block_uuid_1",
                        "properties": {
                            "type": "heading_1",
                            "properties": {
                                "rich_text": {
                                    "rich_text_type": "text",
                                    "text": {
                                        "content": "Heading Block Content"
                                    },
                                    "annotations": {
                                        "bold": True,
                                        "italics": False,
                                        "underline": False,
                                        "text_size": 32
                                    }
                                }
                            }
                        },
                        "children": []
                    }
                },
                "parent": {
                    "table": "block",
                    "uuid": "block_uuid_1",
                    "key": ["children"],
                    "value": "block_uuid_6",
                    "where": "append",
                    "type": "list_insert"
                },
                "type": "create"
            }]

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

    def test_create_space_success(self):
        expected_response = [
            {
                "operation_id": {
                    "children": [],
                    "deleted": False,
                    "deleted_at": None,
                    "deleted_by_parent": False,
                    "parent_uuid": "site_uuid_2",
                    "properties": {
                        "title": {
                            "rich_text": {
                                "annotations": {
                                    "bold": True,
                                    "italics": False,
                                    "text_size": 32,
                                    "underline": False
                                },
                                "rich_text_type": "text",
                                "text": {
                                    "content": "My First Space",
                                    "link": None
                                }
                            }
                        }
                    },
                    "user_id": 2,
                    "uuid": "space_uuid_4"
                }
            }
        ]

        response = self.api_call(user_id=2, payload=self.success_space_payload)
        self.assertEqual(response.json(), expected_response)
        self.assertEqual(response.status_code, 201)

        column_names = ["id", "uuid", "user_id", "children", "parent_uuid", "properties", "deleted",
                        "deleted_at", "deleted_by_parent"]
        db_result = self.check_db(uuid="space_uuid_4", model="space", column_names=column_names)
        self.assertEqual(db_result["uuid"], "space_uuid_4")
        self.assertEqual(db_result["children"], [])

        column_names = ["id", "uuid", "user_id", "children", "private_url", "public_url", "properties"]
        db_result = self.check_db(uuid="site_uuid_2", model="site", column_names=column_names)
        self.assertEqual(db_result["children"], ["space_uuid_3", "space_uuid_4"])

    def test_create_card_success_append(self):
        expected_response = [
            {
                "operation_id": {
                    "children": [],
                    "deleted": False,
                    "deleted_at": None,
                    "deleted_by_parent": False,
                    "parent_uuid": "site_uuid_2",
                    "properties": {
                        "title": {
                            "rich_text": {
                                "annotations": {
                                    "bold": True,
                                    "italics": False,
                                    "text_size": 32,
                                    "underline": False
                                },
                                "rich_text_type": "text",
                                "text": {
                                    "content": "My First Space",
                                    "link": None
                                }
                            }
                        }
                    },
                    "user_id": 2,
                    "uuid": "space_uuid_4"
                }
            }
        ]

        response = self.api_call(user_id=2, payload=self.success_space_payload)
        self.assertEqual(response.json(), expected_response)
        self.assertEqual(response.status_code, 201)

        column_names = ["id", "uuid", "user_id", "children", "parent_uuid", "properties", "deleted",
                        "deleted_at", "deleted_by_parent"]
        db_result = self.check_db(uuid="space_uuid_4", model="space", column_names=column_names)
        self.assertEqual(db_result["uuid"], "space_uuid_4")
        self.assertEqual(db_result["children"], [])

        column_names = ["id", "uuid", "user_id", "children", "private_url", "public_url", "properties"]
        db_result = self.check_db(uuid="site_uuid_2", model="site", column_names=column_names)
        self.assertEqual(db_result["children"], ["space_uuid_3", "space_uuid_4"])

    def test_create_space_wrong_parent_key(self):
        self.success_space_payload[0]["parent"]["key"] = ["sub_url"]
        response = self.api_call(user_id=2, payload=self.success_space_payload)
        self.assertEqual(response.json(), {
            "Error": "Error parsing operation"
        })
        self.assertEqual(response.status_code, 404)
        self.check_not_in_db(uuid="space_uuid_4", model="space")

    def test_create_space_same_parent_value_child_uuid(self):
        self.success_space_payload[0]["parent"]["value"] = "space_uuid_5"
        response = self.api_call(user_id=2, payload=self.success_space_payload)
        self.assertEqual(response.json(), {
            "Error": "Error parsing operation"
        })
        self.assertEqual(response.status_code, 404)
        self.check_not_in_db(uuid="space_uuid_4", model="space")

    def test_expired_jwt(self):
        response = self.api_call(user_id=2, payload=self.success_space_payload, expired_jwt=True)
        self.assertEqual(response.json(), {
            "Error": "JWT Invalid"
        })
        self.assertEqual(response.status_code, 401)
        self.check_not_in_db(uuid="space_uuid_4", model="space")

    def test_prematurely_pass_in_child_user_id(self):
        self.success_space_payload[0]["child"]["child"]["user_id"] = 2
        response = self.api_call(user_id=2, payload=self.success_space_payload)
        self.assertEqual(response.json(), {
            "Error": "Error parsing operation"
        })
        self.assertEqual(response.status_code, 404)
        self.check_not_in_db(uuid="space_uuid_4", model="space")

    def test_prematurely_pass_in_parent_user_id(self):
        self.success_space_payload[0]["parent"]["user_id"] = 2
        response = self.api_call(user_id=2, payload=self.success_space_payload)
        self.assertEqual(response.json(), {
            "Error": "Error parsing operation"
        })
        self.assertEqual(response.status_code, 404)
        self.check_not_in_db(uuid="space_uuid_4", model="space")

    def test_child_parent_uuid_equals_parents_uuid(self):
        self.success_space_payload[0]["parent"]["uuid"] = "site_uuid_3"
        response = self.api_call(user_id=2, payload=self.success_space_payload)
        self.assertEqual(response.json(), {
            "Error": "Error parsing operation"
        })
        self.assertEqual(response.status_code, 404)
        self.check_not_in_db(uuid="space_uuid_4", model="space")

    def test_child_parent_relationship_wrong(self):
        self.success_space_payload[0]["child"]["table"] = "page"
        response = self.api_call(user_id=2, payload=self.success_space_payload)
        self.assertEqual(response.json(), {
            "Error": "Error parsing operation"
        })
        self.assertEqual(response.status_code, 404)
        self.check_not_in_db(uuid="space_uuid_4", model="space")

    def test_wrong_schema_extra_field(self):
        self.success_space_payload[0]["child"]["extra_field"] = "extra"
        response = self.api_call(user_id=2, payload=self.success_space_payload)
        self.assertEqual(response.json(), {
            "Error": "Error parsing operation"
        })
        self.assertEqual(response.status_code, 404)

    def test_wrong_schema_error(self):
        self.success_space_payload[0]["parent"]["uuid"] = 1
        response = self.api_call(user_id=2, payload=self.success_space_payload)
        self.assertEqual(response.json(), {
            "Error": "Error parsing operation"
        })
        self.assertEqual(response.status_code, 404)
        self.check_not_in_db(uuid="space_uuid_4", model="space")

    def test_invalid_user_id(self):
        response = self.api_call(user_id=3, payload=self.success_space_payload)

        self.assertEqual(response.json()["Error"], "Internal Server Error")
        self.assertEqual(response.status_code, 500)
        self.check_not_in_db(uuid="space_uuid_4", model="space")

    def test_wrong_type(self):
        self.success_space_payload[0]["type"] = "createe"
        response = self.api_call(user_id=2, payload=self.success_space_payload)
        self.assertEqual(response.json(), {
            "Error": "Error parsing operation"
        })
        self.assertEqual(response.status_code, 404)
        self.check_not_in_db(uuid="space_uuid_4", model="space")

    def test_wrong_user(self):
        response = self.api_call(user_id=1, payload=self.success_space_payload)
        self.assertEqual(response.json(), {'Error': 'Internal Server Error',
                                           'Message': 'No row was found when one was required'})
        self.assertEqual(response.status_code, 500)
        self.check_not_in_db(uuid="space_uuid_4", model="space")

    def test_invalid_table(self):
        self.success_space_payload[0]["child"]["table"] = "wrong_table"
        response = self.api_call(user_id=2, payload=self.success_space_payload)
        self.assertEqual(response.json(), {
            "Error": "Error parsing operation"
        })
        self.assertEqual(response.status_code, 404)
        self.check_not_in_db(uuid="space_uuid_4", model="space")

    def test_wrong_child_table(self):
        self.success_space_payload[0]["child"]["table"] = "card"
        response = self.api_call(user_id=2, payload=self.success_space_payload)
        self.assertEqual(response.json(), {
            "Error": "Error parsing operation"
        })
        self.assertEqual(response.status_code, 404)
        self.check_not_in_db(uuid="space_uuid_4", model="space")

    def test_cant_create_site(self):
        self.success_space_payload[0]["child"]["table"] = "site"
        response = self.api_call(user_id=2, payload=self.success_space_payload)
        self.assertEqual(response.json(), {
            "Error": "Error parsing operation"
        })
        self.assertEqual(response.status_code, 404)
        self.check_not_in_db(uuid="space_uuid_4", model="space")

    def test_space_uuid_not_unique(self):
        self.success_space_payload[0]["child"]["child"]["uuid"] = "space_uuid_3"
        self.success_space_payload[0]["parent"]["value"] = "space_uuid_3"
        response = self.api_call(user_id=2, payload=self.success_space_payload)

        self.assertEqual(response.json()["Error"], "Internal Server Error")
        self.assertEqual(response.status_code, 500)
        self.check_not_in_db(uuid="space_uuid_4", model="space")

    def test_model_children_not_empty(self):
        self.success_space_payload[0]["child"]["child"]["children"] = ["site"]
        response = self.api_call(user_id=2, payload=self.success_space_payload)
        self.assertEqual(response.json(), {
            "Error": "Error parsing operation"
        })
        self.assertEqual(response.status_code, 404)
        self.check_not_in_db(uuid="space_uuid_4", model="space")

    def test_model_deleted_checks_failing_not_empty_space(self):
        # First Check
        self.success_space_payload[0]["child"]["child"]["deleted"] = True
        response = self.api_call(user_id=2, payload=self.success_space_payload)
        self.assertEqual(response.json(), {
            "Error": "Error parsing operation"
        })
        self.assertEqual(response.status_code, 404)
        self.check_not_in_db(uuid="space_uuid_4", model="space")

        # Second Check
        self.success_space_payload[0]["child"]["child"]["deleted"] = False
        self.success_space_payload[0]["child"]["child"]["deleted_at"] = "2024-10-03 12:00:00"
        response = self.api_call(user_id=2, payload=self.success_space_payload)
        self.assertEqual(response.json(), {
            "Error": "Error parsing operation"
        })
        self.assertEqual(response.status_code, 404)
        self.check_not_in_db(uuid="space_uuid_4", model="space")

        # Third Check
        self.success_space_payload[0]["child"]["child"]["deleted"] = False
        self.success_space_payload[0]["child"]["child"]["deleted_at"] = None
        self.success_space_payload[0]["child"]["child"]["deleted_by_parent"] = True
        response = self.api_call(user_id=2, payload=self.success_space_payload)
        self.assertEqual(response.json(), {
            "Error": "Error parsing operation"
        })
        self.assertEqual(response.status_code, 404)
        self.check_not_in_db(uuid="space_uuid_4", model="space")

    def test_create_page_success(self):
        expected_response = [{
            "operation_create_page": {
              "children": [],
              "deleted": False,
              "deleted_at": None,
              "deleted_by_parent": False,
              "parent_uuid": "space_uuid_3",
              "properties": {
                "title": {
                  "rich_text": {
                    "annotations": {
                      "bold": False,
                      "italics": False,
                      "text_size": 12,
                      "underline": False
                    },
                    "rich_text_type": "text",
                    "text": {
                      "content": "Sample Page Title",
                      "link": None
                    }
                  }
                }
              },
              "user_id": 2,
              "uuid": "page_uuid_5"
            }
          }]

        response = self.api_call(user_id=2, payload=self.create_page_operation)

        self.assertEqual(response.json(), expected_response)
        self.assertEqual(response.status_code, 201)

        column_names = ["id", "uuid", "user_id", "children", "parent_uuid", "properties", "deleted",
                        "deleted_at", "deleted_by_parent"]
        db_result = self.check_db(uuid="page_uuid_5", model="page", column_names=column_names)
        self.assertEqual(db_result["uuid"], "page_uuid_5")
        self.assertEqual(db_result["children"], [])

        column_names = ["id", "uuid", "user_id", "children", "parent_uuid", "properties", "deleted",
                        "deleted_at", "deleted_by_parent"]
        db_result = self.check_db(uuid="space_uuid_3", model="space", column_names=column_names)
        self.assertEqual(db_result["children"], ["page_uuid_4", "page_uuid_5"])

    def test_model_deleted_checks_failing_not_empty_page(self):
        # First Check
        self.create_page_operation[0]["child"]["child"]["deleted"] = True
        response = self.api_call(user_id=2, payload=self.create_page_operation)
        self.assertEqual(response.json(), {
            "Error": "Error parsing operation"
        })
        self.assertEqual(response.status_code, 404)
        self.check_not_in_db(uuid="space_uuid_4", model="space")

        # Second Check
        self.create_page_operation[0]["child"]["child"]["deleted"] = False
        self.create_page_operation[0]["child"]["child"]["deleted_at"] = "2024-10-03 12:00:00"
        response = self.api_call(user_id=2, payload=self.create_page_operation)
        self.assertEqual(response.json(), {
            "Error": "Error parsing operation"
        })
        self.assertEqual(response.status_code, 404)
        self.check_not_in_db(uuid="space_uuid_4", model="space")

        # Third Check
        self.create_page_operation[0]["child"]["child"]["deleted"] = False
        self.create_page_operation[0]["child"]["child"]["deleted_at"] = None
        self.create_page_operation[0]["child"]["child"]["deleted_by_parent"] = True
        response = self.api_call(user_id=2, payload=self.create_page_operation)
        self.assertEqual(response.json(), {
            "Error": "Error parsing operation"
        })
        self.assertEqual(response.status_code, 404)
        self.check_not_in_db(uuid="page_uuid_5", model="page")

    def test_children_not_empty_page(self):
        self.create_page_operation[0]["child"]["child"]["children"] = ["site"]
        response = self.api_call(user_id=2, payload=self.create_page_operation)
        self.assertEqual(response.json(), {
            "Error": "Error parsing operation"
        })
        self.assertEqual(response.status_code, 404)
        self.check_not_in_db(uuid="page_uuid_5", model="page")

    def test_create_card_success(self):
        expected_response = [
          {
            "operation_create_card": {
              "children": [],
              "deleted": False,
              "deleted_at": None,
              "deleted_by_parent": False,
              "height": 300,
              "parent_uuid": "page_uuid_4",
              "properties": {
                "title": {
                  "rich_text": {
                    "annotations": {
                      "bold": False,
                      "italics": False,
                      "text_size": 14,
                      "underline": False
                    },
                    "rich_text_type": "text",
                    "text": {
                      "content": "Sample Card Title",
                      "link": None
                    }
                  }
                }
              },
              "user_id": 2,
              "uuid": "card_uuid_6",
              "width": 400,
              "x_position": 50,
              "y_position": 75
            }
          }
        ]

        response = self.api_call(user_id=2, payload=self.create_card_operation)

        self.assertEqual(response.json(), expected_response)
        self.assertEqual(response.status_code, 201)

        column_names = ["id", "uuid", "user_id", "children", "parent_uuid", "properties",
                        "width", "height", "x_position", "y_position", "deleted", "deleted_at",
                        "deleted_by_parent"]
        db_result = self.check_db(uuid="card_uuid_6", model="card", column_names=column_names)
        self.assertEqual(db_result["uuid"], "card_uuid_6")
        self.assertEqual(db_result["children"], [])

        column_names = ["id", "uuid", "user_id", "children", "parent_uuid", "properties", "deleted",
                        "deleted_at", "deleted_by_parent"]
        db_result = self.check_db(uuid="page_uuid_4", model="page", column_names=column_names)
        self.assertEqual(db_result["children"], ["card_uuid_6"])

    def test_model_deleted_checks_failing_not_empty_card(self):
        # First Check
        self.create_card_operation[0]["child"]["child"]["deleted"] = True
        response = self.api_call(user_id=2, payload=self.create_card_operation)
        self.assertEqual(response.json(), {
            "Error": "Error parsing operation"
        })
        self.assertEqual(response.status_code, 404)
        self.check_not_in_db(uuid="card_uuid_6", model="card")

        # Second Check
        self.create_card_operation[0]["child"]["child"]["deleted"] = False
        self.create_card_operation[0]["child"]["child"]["deleted_at"] = "2024-10-03 12:00:00"
        response = self.api_call(user_id=2, payload=self.create_card_operation)
        self.assertEqual(response.json(), {
            "Error": "Error parsing operation"
        })
        self.assertEqual(response.status_code, 404)
        self.check_not_in_db(uuid="card_uuid_6", model="card")

        # Third Check
        self.create_card_operation[0]["child"]["child"]["deleted"] = False
        self.create_card_operation[0]["child"]["child"]["deleted_at"] = None
        self.create_card_operation[0]["child"]["child"]["deleted_by_parent"] = True
        response = self.api_call(user_id=2, payload=self.create_card_operation)
        self.assertEqual(response.json(), {
            "Error": "Error parsing operation"
        })
        self.assertEqual(response.status_code, 404)
        self.check_not_in_db(uuid="card_uuid_6", model="card")

    def test_children_not_empty_card(self):
        self.create_card_operation[0]["child"]["child"]["children"] = ["site"]
        response = self.api_call(user_id=2, payload=self.create_card_operation)
        self.assertEqual(response.json(), {
            "Error": "Error parsing operation"
        })
        self.assertEqual(response.status_code, 404)
        self.check_not_in_db(uuid="card_uuid_6", model="card")

    def test_create_block_parent_card_success(self):
        expected_response = [
          {
            "operation_create_block_with_card_parent": {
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
                      "italics": True,
                      "text_size": 12,
                      "underline": False
                    },
                    "rich_text_type": "text",
                    "text": {
                      "content": "Paragraph Block Content",
                      "link": None
                    }
                  }
                },
                "type": "paragraph"
              },
              "user_id": 1,
              "uuid": "block_uuid_6"
            }
          }
        ]

        response = self.api_call(user_id=1, payload=self.create_block_operation_parent_card)
        self.assertEqual(response.json(), expected_response)
        self.assertEqual(response.status_code, 201)

        column_names = ["id", "uuid", "user_id", "properties", "children", "parent_block_uuid",
                        "parent_card_uuid", "deleted", "deleted_at", "deleted_by_parent"]
        db_result = self.check_db(uuid="block_uuid_6", model="block", column_names=column_names)
        self.assertEqual(db_result["uuid"], "block_uuid_6")
        self.assertEqual(db_result["children"], [])

        column_names = ["id", "uuid", "user_id", "children", "parent_uuid", "properties",
                        "width", "height", "x_position", "y_position", "deleted", "deleted_at",
                        "deleted_by_parent"]
        db_result = self.check_db(uuid="card_uuid_1", model="card", column_names=column_names)
        self.assertEqual(db_result["children"], ['block_uuid_1', 'block_uuid_2', 'block_uuid_6'])

    def test_parent_card_uuid_not_parent_uuid(self):
        self.create_block_operation_parent_card[0]["child"]["child"]["parent_card_uuid"] = "card_uuid_2"
        response = self.api_call(user_id=1, payload=self.create_block_operation_parent_card)
        self.assertEqual(response.json(), {
            "Error": "Error parsing operation"
        })
        self.assertEqual(response.status_code, 404)
        self.check_not_in_db(uuid="block_uuid_6", model="block")

    def test_both_parent_card_and_block_uuid(self):
        self.create_block_operation_parent_card[0]["child"]["child"]["parent_block_uuid"] = "block_uuid_1"
        response = self.api_call(user_id=1, payload=self.create_block_operation_parent_card)
        self.assertEqual(response.json(), {
            "Error": "Error parsing operation"
        })
        self.assertEqual(response.status_code, 404)
        self.check_not_in_db(uuid="block_uuid_6", model="block")

    def test_neither_parent_card_and_block_uuid(self):
        self.create_block_operation_parent_card[0]["child"]["child"]["parent_card_uuid"] = None
        response = self.api_call(user_id=1, payload=self.create_block_operation_parent_card)
        self.assertEqual(response.json(), {
            "Error": "Error parsing operation"
        })
        self.assertEqual(response.status_code, 404)
        self.check_not_in_db(uuid="block_uuid_6", model="block")

    def test_create_block_parent_block_success(self):
        expected_response = [
          {
            "operation_create_block_with_block_parent": {
              "children": [],
              "deleted": False,
              "deleted_at": None,
              "deleted_by_parent": False,
              "parent_block_uuid": "block_uuid_1",
              "parent_card_uuid": None,
              "properties": {
                "properties": {
                  "rich_text": {
                    "annotations": {
                      "bold": True,
                      "italics": False,
                      "text_size": 32,
                      "underline": False
                    },
                    "rich_text_type": "text",
                    "text": {
                      "content": "Heading Block Content",
                      "link": None
                    }
                  }
                },
                "type": "heading_1"
              },
              "user_id": 1,
              "uuid": "block_uuid_6"
            }
          }
        ]

        response = self.api_call(user_id=1, payload=self.create_block_operation_parent_block)
        self.assertEqual(response.json(), expected_response)
        self.assertEqual(response.status_code, 201)

        column_names = ["id", "uuid", "user_id", "properties", "children", "parent_block_uuid",
                        "parent_card_uuid", "deleted", "deleted_at", "deleted_by_parent"]
        db_result = self.check_db(uuid="block_uuid_6", model="block", column_names=column_names)
        self.assertEqual(db_result["uuid"], "block_uuid_6")
        self.assertEqual(db_result["children"], [])

        column_names = ["id", "uuid", "user_id", "properties", "children", "parent_block_uuid",
                        "parent_card_uuid", "deleted", "deleted_at", "deleted_by_parent"]
        db_result = self.check_db(uuid="block_uuid_1", model="block", column_names=column_names)
        self.assertEqual(db_result["children"], ['block_uuid_6'])

    def test_model_deleted_checks_failing_not_empty_block(self):
        # First Check
        self.create_block_operation_parent_block[0]["child"]["child"]["deleted"] = True
        response = self.api_call(user_id=1, payload=self.create_block_operation_parent_block)
        self.assertEqual(response.json(), {
            "Error": "Error parsing operation"
        })
        self.assertEqual(response.status_code, 404)
        self.check_not_in_db(uuid="block_uuid_6", model="block")

        # Second Check
        self.create_block_operation_parent_block[0]["child"]["child"]["deleted"] = False
        self.create_block_operation_parent_block[0]["child"]["child"]["deleted_at"] = "2024-10-03 12:00:00"
        response = self.api_call(user_id=1, payload=self.create_block_operation_parent_block)
        self.assertEqual(response.json(), {
            "Error": "Error parsing operation"
        })
        self.assertEqual(response.status_code, 404)
        self.check_not_in_db(uuid="block_uuid_6", model="block")

        # Third Check
        self.create_block_operation_parent_block[0]["child"]["child"]["deleted"] = False
        self.create_block_operation_parent_block[0]["child"]["child"]["deleted_at"] = None
        self.create_block_operation_parent_block[0]["child"]["child"]["deleted_by_parent"] = True
        response = self.api_call(user_id=1, payload=self.create_block_operation_parent_block)
        self.assertEqual(response.json(), {
            "Error": "Error parsing operation"
        })
        self.assertEqual(response.status_code, 404)
        self.check_not_in_db(uuid="block_uuid_6", model="block")

    def test_children_not_empty_block(self):
        self.create_block_operation_parent_block[0]["child"]["child"]["children"] = ["site"]
        response = self.api_call(user_id=1, payload=self.create_block_operation_parent_block)
        self.assertEqual(response.json(), {
            "Error": "Error parsing operation"
        })
        self.assertEqual(response.status_code, 404)
        self.check_not_in_db(uuid="block_uuid_6", model="block")

    def test_parent_block_uuid_not_parent_uuid(self):
        self.create_block_operation_parent_card[0]["child"]["child"]["parent_block_uuid"] = "block_uuid_2"
        response = self.api_call(user_id=1, payload=self.create_block_operation_parent_card)
        self.assertEqual(response.json(), {
            "Error": "Error parsing operation"
        })
        self.assertEqual(response.status_code, 404)
        self.check_not_in_db(uuid="block_uuid_6", model="block")


if __name__ == '__main__':
    main()
