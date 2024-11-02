import json
from unittest import TestCase, main
import requests
from typing import Any

from server.tests.integration_tests.jwt_engine import generate_test_token, generate_test_token_expired
from server.tests.integration_tests.routing import ApiCallsSql
from server.tests.integration_tests.urls import URLs
from server.tests.integration_tests.utils.sql_db_transaction import prime_database

recursive_site_1 = {
    "block - block_uuid_1": {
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
        "uuid": "block_uuid_1"
    },
    "block - block_uuid_2": {
        "children": [
            "block_uuid_3"
        ],
        "deleted": False,
        "deleted_at": None,
        "deleted_by_parent": False,
        "parent_block_uuid": None,
        "parent_card_uuid": "card_uuid_1",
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
                        "content": "User 1s Heading Block",
                        "link": None
                    }
                }
            },
            "type": "heading_1"
        },
        "user_id": 1,
        "uuid": "block_uuid_2"
    },
    "block - block_uuid_3": {
        "children": [],
        "deleted": False,
        "deleted_at": None,
        "deleted_by_parent": False,
        "parent_block_uuid": "block_uuid_2",
        "parent_card_uuid": None,
        "properties": {
            "properties": {
                "rich_text": {
                    "annotations": {
                        "bold": True,
                        "italics": False,
                        "text_size": 16,
                        "underline": False
                    },
                    "rich_text_type": "text",
                    "text": {
                        "content": "User 1s Bulleted Item",
                        "link": None
                    }
                }
            },
            "type": "bulleted_list"
        },
        "user_id": 1,
        "uuid": "block_uuid_3"
    },
    "card - card_uuid_1": {
        "children": [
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
    },
    "card - card_uuid_2": {
        "children": [],
        "deleted": False,
        "deleted_at": None,
        "deleted_by_parent": False,
        "height": 300,
        "parent_uuid": "page_uuid_1",
        "properties": {
            "title": {
                "rich_text": {
                    "annotations": {
                        "bold": True,
                        "italics": False,
                        "text_size": 18,
                        "underline": False
                    },
                    "rich_text_type": "text",
                    "text": {
                        "content": "User 1s Card 2",
                        "link": None
                    }
                }
            }
        },
        "user_id": 1,
        "uuid": "card_uuid_2",
        "width": 400,
        "x_position": 100,
        "y_position": 100
    },
    "page - page_uuid_1": {
        "children": [
            "card_uuid_1",
            "card_uuid_2"
        ],
        "deleted": False,
        "deleted_at": None,
        "deleted_by_parent": False,
        "parent_uuid": "space_uuid_1",
        "properties": {
            "title": {
                "rich_text": {
                    "annotations": {
                        "bold": False,
                        "italics": False,
                        "text_size": 20,
                        "underline": False
                    },
                    "rich_text_type": "text",
                    "text": {
                        "content": "User 1s Page 1",
                        "link": None
                    }
                }
            }
        },
        "user_id": 1,
        "uuid": "page_uuid_1"
    },
    "page - page_uuid_2": {
        "children": [
            "card_uuid_3"
        ],
        "deleted": False,
        "deleted_at": None,
        "deleted_by_parent": False,
        "parent_uuid": "space_uuid_1",
        "properties": {
            "title": {
                "rich_text": {
                    "annotations": {
                        "bold": True,
                        "italics": True,
                        "text_size": 20,
                        "underline": False
                    },
                    "rich_text_type": "text",
                    "text": {
                        "content": "User 1s Page 2",
                        "link": None
                    }
                }
            }
        },
        "user_id": 1,
        "uuid": "page_uuid_2"
    },
    "site - site_uuid_1": {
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
        "uuid": "site_uuid_1"
    },
    "space - space_uuid_1": {
        "children": [
            "page_uuid_1",
            "page_uuid_2"
        ],
        "deleted": False,
        "deleted_at": None,
        "deleted_by_parent": False,
        "parent_uuid": "site_uuid_1",
        "properties": {
            "title": {
                "rich_text": {
                    "annotations": {
                        "bold": False,
                        "italics": True,
                        "text_size": 24,
                        "underline": False
                    },
                    "rich_text_type": "text",
                    "text": {
                        "content": "User 1s Space 1",
                        "link": None
                    }
                }
            }
        },
        "user_id": 1,
        "uuid": "space_uuid_1"
    }
}

recursive_site_1_page_break_point = {
    "page - page_uuid_1": {
        "children": [
            "card_uuid_1",
            "card_uuid_2"
        ],
        "deleted": False,
        "deleted_at": None,
        "deleted_by_parent": False,
        "parent_uuid": "space_uuid_1",
        "properties": {
            "title": {
                "rich_text": {
                    "annotations": {
                        "bold": False,
                        "italics": False,
                        "text_size": 20,
                        "underline": False
                    },
                    "rich_text_type": "text",
                    "text": {
                        "content": "User 1s Page 1",
                        "link": None
                    }
                }
            }
        },
        "user_id": 1,
        "uuid": "page_uuid_1"
    },
    "page - page_uuid_2": {
        "children": [
            "card_uuid_3"
        ],
        "deleted": False,
        "deleted_at": None,
        "deleted_by_parent": False,
        "parent_uuid": "space_uuid_1",
        "properties": {
            "title": {
                "rich_text": {
                    "annotations": {
                        "bold": True,
                        "italics": True,
                        "text_size": 20,
                        "underline": False
                    },
                    "rich_text_type": "text",
                    "text": {
                        "content": "User 1s Page 2",
                        "link": None
                    }
                }
            }
        },
        "user_id": 1,
        "uuid": "page_uuid_2"
    },
    "site - site_uuid_1": {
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
        "uuid": "site_uuid_1"
    },
    "space - space_uuid_1": {
        "children": [
            "page_uuid_1",
            "page_uuid_2"
        ],
        "deleted": False,
        "deleted_at": None,
        "deleted_by_parent": False,
        "parent_uuid": "site_uuid_1",
        "properties": {
            "title": {
                "rich_text": {
                    "annotations": {
                        "bold": False,
                        "italics": True,
                        "text_size": 24,
                        "underline": False
                    },
                    "rich_text_type": "text",
                    "text": {
                        "content": "User 1s Space 1",
                        "link": None
                    }
                }
            }
        },
        "user_id": 1,
        "uuid": "space_uuid_1"
    }
}


class TestGetRecursive(TestCase):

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

        return requests.post(
            url=URLs().components + '/transactions/post',
            headers=headers,
            data=json.dumps(payload, indent=4)
        )

    def test_get_recursive_success(self):
        # Get the user id from the token
        payload = {
            "start_point": "site",
            "uuid": "site_uuid_1",
            "type": "get_recursive"
        }

        response = self.api_call(user_id=1, payload=payload)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), recursive_site_1)

    def test_get_recursive_success_break_point(self):
        # Get the user id from the token
        payload = {
            "start_point": "site",
            "uuid": "site_uuid_1",
            "type": "get_recursive",
            "break_point": "page"
        }

        response = self.api_call(user_id=1, payload=payload)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), recursive_site_1_page_break_point)

    def test_expired_jwt(self):
        payload = {
            "start_point": "site",
            "uuid": "site_uuid_1",
            "type": "get_recursive"
        }

        response = self.api_call(user_id=1, payload=payload, expired_jwt=True)
        self.assertEqual(response.json(), {
            "Error": "JWT Invalid"
        })
        self.assertEqual(response.status_code, 401)

    def test_wrong_user(self):
        payload = {
            "start_point": "site",
            "uuid": "site_uuid_1",
            "type": "get_recursive"
        }

        response = self.api_call(user_id=3, payload=payload)
        self.assertEqual(response.status_code, 500)
        self.assertEqual(response.json(), {
            "Error": "Internal Server Error",
            "Message": "No row was found when one was required"
        })

    def test_wrong_uuid(self):
        payload = {
            "start_point": "page",
            "uuid": "site_uuid_6",
            "type": "get_recursive"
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
            "type": "get_recursive"
        }

        response = self.api_call(user_id=1, payload=payload)
        self.assertEqual(response.status_code, 500)
        self.assertEqual(response.json(), {
            "Message": "'pagesss' is not a valid table type.",
            "error": "Bad Request"
        })

    def test_wrong_type(self):
        payload = {
            "start_point": "page",
            "uuid": "page_uuid_1",
            "type": "get_recursiveee"
        }

        response = self.api_call(user_id=1, payload=payload)
        self.assertEqual(response.status_code, 404)
        expected = {"Error": "Error parsing operation"}
        self.assertEqual(response.json(), expected)

    def test_wrong_break_point(self):
        payload = {
            "start_point": "page",
            "uuid": "page_uuid_1",
            "type": "get_recursive",
            "break_point": "block"
        }

        response = self.api_call(user_id=1, payload=payload)

        self.assertEqual(response.status_code, 404)
        expected = {"Error": "Error parsing operation"}
        self.assertEqual(response.json(), expected)

    def test_break_point_higher_than_start_point(self):
        payload = {
            "start_point": "page",
            "uuid": "page_uuid_1",
            "type": "get_recursive",
            "break_point": "space"
        }

        response = self.api_call(user_id=1, payload=payload)
        self.assertEqual(response.status_code, 404)
        expected = {"Error": "Error parsing operation"}
        self.assertEqual(response.json(), expected)

    def test_random_break_point(self):
        payload = {
            "start_point": "page",
            "uuid": "page_uuid_1",
            "type": "get_recursive",
            "break_point": "spaceee"
        }

        response = self.api_call(user_id=1, payload=payload)
        self.assertEqual(response.status_code, 404)
        expected = {"Error": "Error parsing operation"}
        self.assertEqual(response.json(), expected)


if __name__ == '__main__':
    main()
