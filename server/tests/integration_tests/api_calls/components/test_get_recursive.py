import json
from unittest import TestCase, main
import requests

from server.tests.integration_tests.jwt_engine import decode_jwt, SecretKey, generate_test_token
from server.tests.integration_tests.routing import ApiCallsSql
from server.tests.integration_tests.urls import URLs
from server.tests.integration_tests.utils.sql_db_transaction import prime_database


recursive_get_site_1 = {
  "site": {
    "uuid": "site_uuid_1",
    "user_id": 1,
    "children": [
      "space_uuid_1",
      "space_uuid_2",
      "space_uuid_3"
    ],
    "private_url": "private_url_1",
    "public_url": "public_url_1",
    "properties": {
      "title": {
        "rich_text": {
          "rich_text_type": "text",
          "text": {
            "content": "User 1s Site",
            "link": None
          },
          "annotations": {
            "bold": False,
            "italics": False,
            "underline": False,
            "text_size": 32
          }
        }
      },
      "bio": {
        "rich_text": {
          "rich_text_type": "text",
          "text": {
            "content": "Welcome to my site!",
            "link": None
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
    "spaces": [
      {
        "uuid": "space_uuid_1",
        "user_id": 1,
        "children": [
          "page_uuid_1",
          "page_uuid_2"
        ],
        "properties": {
          "rich_text": {
            "rich_text_type": "text",
            "text": {
              "content": "User 1s Space 1",
              "link": None
            },
            "annotations": {
              "bold": False,
              "italics": True,
              "underline": False,
              "text_size": 24
            }
          }
        },
        "sub_url": "space1",
        "deleted": False,
        "deleted_at": None,
        "pages": [
          {
            "uuid": "page_uuid_1",
            "user_id": 1,
            "children": [
              "card_uuid_1",
              "card_uuid_2"
            ],
            "properties": {
              "rich_text": {
                "rich_text_type": "text",
                "text": {
                  "content": "User 1s Page 1",
                  "link": None
                },
                "annotations": {
                  "bold": False,
                  "italics": False,
                  "underline": False,
                  "text_size": 20
                }
              }
            },
            "sub_url": "page1",
            "deleted": False,
            "deleted_at": None,
            "cards": [
              {
                "uuid": "card_uuid_1",
                "user_id": 1,
                "children": [
                  "block_uuid_1",
                  "block_uuid_2"
                ],
                "properties": {
                  "rich_text": {
                    "rich_text_type": "text",
                    "text": {
                      "content": "User 1s Card 1",
                      "link": None
                    },
                    "annotations": {
                      "bold": False,
                      "italics": False,
                      "underline": False,
                      "text_size": 18
                    }
                  }
                },
                "width": 400,
                "height": 300,
                "x_position": 0,
                "y_position": 0,
                "sub_url": "card1",
                "deleted": False,
                "deleted_at": None,
                "blocks": [
                  {
                    "uuid": "block_uuid_1",
                    "user_id": 1,
                    "properties": {
                      "type": "paragraph",
                      "properties": {
                        "rich_text": {
                          "rich_text_type": "text",
                          "text": {
                            "content": "User 1s Block 1",
                            "link": None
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
                    "children": [],
                    "deleted": False,
                    "deleted_at": None
                  },
                  {
                    "uuid": "block_uuid_2",
                    "user_id": 1,
                    "properties": {
                      "type": "heading_1",
                      "properties": {
                        "rich_text": {
                          "rich_text_type": "text",
                          "text": {
                            "content": "User 1s Heading Block",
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
                    },
                    "children": [],
                    "deleted": False,
                    "deleted_at": None
                  }
                ]
              },
              {
                "uuid": "card_uuid_2",
                "user_id": 1,
                "children": [],
                "properties": {
                  "rich_text": {
                    "rich_text_type": "text",
                    "text": {
                      "content": "User 1s Card 2",
                      "link": None
                    },
                    "annotations": {
                      "bold": True,
                      "italics": False,
                      "underline": False,
                      "text_size": 18
                    }
                  }
                },
                "width": 400,
                "height": 300,
                "x_position": 100,
                "y_position": 100,
                "sub_url": "card2",
                "deleted": False,
                "deleted_at": None
              }
            ]
          },
          {
            "uuid": "page_uuid_2",
            "user_id": 1,
            "children": [
              "card_uuid_3"
            ],
            "properties": {
              "rich_text": {
                "rich_text_type": "text",
                "text": {
                  "content": "User 1s Page 2",
                  "link": None
                },
                "annotations": {
                  "bold": True,
                  "italics": True,
                  "underline": False,
                  "text_size": 20
                }
              }
            },
            "sub_url": "page2",
            "deleted": False,
            "deleted_at": None
          }
        ]
      },
      {
        "uuid": "space_uuid_2",
        "user_id": 1,
        "children": [
          "page_uuid_3"
        ],
        "properties": {
          "rich_text": {
            "rich_text_type": "text",
            "text": {
              "content": "User 1s Space 2",
              "link": None
            },
            "annotations": {
              "bold": True,
              "italics": False,
              "underline": False,
              "text_size": 24
            }
          }
        },
        "sub_url": "space2",
        "deleted": False,
        "deleted_at": None,
        "pages": [
          {
            "uuid": "page_uuid_3",
            "user_id": 1,
            "children": [
              "card_uuid_4"
            ],
            "properties": {
              "rich_text": {
                "rich_text_type": "text",
                "text": {
                  "content": "User 1s Page 3",
                  "link": None
                },
                "annotations": {
                  "bold": False,
                  "italics": False,
                  "underline": True,
                  "text_size": 20
                }
              }
            },
            "sub_url": "page3",
            "deleted": False,
            "deleted_at": None,
            "cards": [
              {
                "uuid": "card_uuid_4",
                "user_id": 1,
                "children": [],
                "properties": {
                  "rich_text": {
                    "rich_text_type": "text",
                    "text": {
                      "content": "User 1s Card 4",
                      "link": None
                    },
                    "annotations": {
                      "bold": False,
                      "italics": False,
                      "underline": True,
                      "text_size": 18
                    }
                  }
                },
                "width": 600,
                "height": 500,
                "x_position": 150,
                "y_position": 150,
                "sub_url": "card4",
                "deleted": False,
                "deleted_at": None
              }
            ]
          }
        ]
      }
    ]
  }
}

recursive_get_site_1_page_break_point = {
  "site": {
    "uuid": "site_uuid_1",
    "user_id": 1,
    "children": [
      "space_uuid_1",
      "space_uuid_2",
      "space_uuid_3"
    ],
    "private_url": "private_url_1",
    "public_url": "public_url_1",
    "properties": {
      "title": {
        "rich_text": {
          "rich_text_type": "text",
          "text": {
            "content": "User 1s Site",
            "link": None
          },
          "annotations": {
            "bold": False,
            "italics": False,
            "underline": False,
            "text_size": 32
          }
        }
      },
      "bio": {
        "rich_text": {
          "rich_text_type": "text",
          "text": {
            "content": "Welcome to my site!",
            "link": None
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
    "spaces": [
      {
        "uuid": "space_uuid_1",
        "user_id": 1,
        "children": [
          "page_uuid_1",
          "page_uuid_2"
        ],
        "properties": {
          "rich_text": {
            "rich_text_type": "text",
            "text": {
              "content": "User 1s Space 1",
              "link": None
            },
            "annotations": {
              "bold": False,
              "italics": True,
              "underline": False,
              "text_size": 24
            }
          }
        },
        "sub_url": "space1",
        "deleted": False,
        "deleted_at": None,
        "pages": [
          {
            "uuid": "page_uuid_1",
            "user_id": 1,
            "children": [
              "card_uuid_1",
              "card_uuid_2"
            ],
            "properties": {
              "rich_text": {
                "rich_text_type": "text",
                "text": {
                  "content": "User 1s Page 1",
                  "link": None
                },
                "annotations": {
                  "bold": False,
                  "italics": False,
                  "underline": False,
                  "text_size": 20
                }
              }
            },
            "sub_url": "page1",
            "deleted": False,
            "deleted_at": None
          },
          {
            "uuid": "page_uuid_2",
            "user_id": 1,
            "children": [
              "card_uuid_3"
            ],
            "properties": {
              "rich_text": {
                "rich_text_type": "text",
                "text": {
                  "content": "User 1s Page 2",
                  "link": None
                },
                "annotations": {
                  "bold": True,
                  "italics": True,
                  "underline": False,
                  "text_size": 20
                }
              }
            },
            "sub_url": "page2",
            "deleted": False,
            "deleted_at": None
          }
        ]
      },
      {
        "uuid": "space_uuid_2",
        "user_id": 1,
        "children": [
          "page_uuid_3"
        ],
        "properties": {
          "rich_text": {
            "rich_text_type": "text",
            "text": {
              "content": "User 1s Space 2",
              "link": None
            },
            "annotations": {
              "bold": True,
              "italics": False,
              "underline": False,
              "text_size": 24
            }
          }
        },
        "sub_url": "space2",
        "deleted": False,
        "deleted_at": None,
        "pages": [
          {
            "uuid": "page_uuid_3",
            "user_id": 1,
            "children": [
              "card_uuid_4"
            ],
            "properties": {
              "rich_text": {
                "rich_text_type": "text",
                "text": {
                  "content": "User 1s Page 3",
                  "link": None
                },
                "annotations": {
                  "bold": False,
                  "italics": False,
                  "underline": True,
                  "text_size": 20
                }
              }
            },
            "sub_url": "page3",
            "deleted": False,
            "deleted_at": None
          }
        ]
      }
    ]
  }
}


class TestGetRecursive(TestCase):

    def setUp(self) -> None:
        prime_database(route=ApiCallsSql.COMPONENTS, sql_file="get.sql")
        self.password = "test"

    @staticmethod
    def generate_jwt(user_id) -> str:
        return generate_test_token(user_id=user_id)

    @classmethod
    def api_call(cls, user_id: int, payload: dict) -> requests.Response:
        headers = {
            'Content-Type': 'application/json',
            'token': cls.generate_jwt(user_id=user_id)
        }
        return requests.get(
            url=URLs().components + '/recursive/get',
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
        self.assertEqual(response.json(), recursive_get_site_1)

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
        self.assertEqual(response.json(), recursive_get_site_1_page_break_point)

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
