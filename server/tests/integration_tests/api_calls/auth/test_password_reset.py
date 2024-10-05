import json
from unittest import TestCase, main

import requests
from requests.auth import HTTPBasicAuth
from sqlalchemy.sql import text

from databases.auth import auth_dal
from routing import ApiCallsSql
from urls import AuthUrl
from utils.sql_db_transaction import prime_database


class TestPasswordReset(TestCase):

    def setUp(self) -> None:
        prime_database(route=ApiCallsSql.USERS, sql_file="password_reset.sql")

    def tearDown(self) -> None:
        pass

    def check_password(self, input_password: str, input_unique_id: str, id: int):
        sql_query = text("SELECT * FROM users WHERE id = :user_id;")

        params = {
            "user_id": id
        }

        with auth_dal.engine.connect() as connection:
            result = connection.execute(sql_query, params)
            user = result.fetchone()
            if user:
                user_unique_id = user[5]
                user_password = user[4]
                self.assertNotEqual(input_password, user_password)
                self.assertNotEqual(input_unique_id, user_unique_id)
            else:
                self.assertEqual(True, False, "user was not returned from the DB")

    @staticmethod
    def api_call(payload: dict, email: str, password: str):
        return requests.post(
            url=AuthUrl().user + '/password/reset',
            headers={'Content-Type': 'application/json'},
            data=json.dumps(payload, indent=4),
            auth=HTTPBasicAuth(email, password)
        )

    def test_get_pass(self):
        response = self.api_call(payload={"unique_id": "unique_id_3"}, email="placeholder", password="password")
        self.assertEqual(200, response.status_code)
        self.assertEqual(1, response.json())
        self.check_password(
            input_password="password3",
            input_unique_id="unique_id_3",
            id=3
        )

    def test_not_confirmed(self):
        response = self.api_call(payload={"unique_id": "unique_id_2"}, email="placeholder", password="password")
        self.assertEqual(401, response.status_code)
        self.assertEqual("User not confirmed", response.json())


if __name__ == '__main__':
    main()
