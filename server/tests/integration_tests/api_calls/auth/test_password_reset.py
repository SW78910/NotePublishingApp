import json
from typing import Optional
from unittest import TestCase, main
from datetime import datetime, timedelta, timezone
import requests

from server.tests.integration_tests.jwt_engine import decode_jwt, SecretKey
from server.tests.integration_tests.routing import ApiCallsSql
from server.tests.integration_tests.urls import URLs
from server.tests.integration_tests.utils.sql_db_transaction import prime_database
from server.tests.integration_tests.test_db.test_db_engine import test_dal
from sqlalchemy.sql import text
import bcrypt
import uuid


class TestPasswordReset(TestCase):

    def setUp(self) -> None:
        prime_database(route=ApiCallsSql.AUTH, sql_file="core_setup.sql")
        self.password = "test"

    def tearDown(self) -> None:
        pass

    @staticmethod
    def api_call(payload: dict) -> requests.Response:
        return requests.post(
            url=URLs().auth + '/password/reset/post',
            headers={'Content-Type': 'application/json'},
            data=json.dumps(payload, indent=4)
        )

    def check_db(self, user_id: int):
        sql_query = text('SELECT * FROM "user" WHERE id = :user_id;')
        params = {
            "user_id": user_id
        }

        with test_dal.engine.connect() as connection:
            result = connection.execute(sql_query, params)
            outcome = result.fetchone()

            column_names = [
                "id", "uuid", "name", "email", "password", "confirmed", "deleted"
            ]

            if outcome is not None:
                outcome = dict(zip(column_names, outcome))
                return outcome
            else:
                self.assertEqual(True, False, "entry not found in db")

    def test_password_reset_post(self):
        payload = {
            "unique_id": "unique_id_1",
            "password": "new_password"
        }

        response = self.api_call(payload=payload)
        user = self.check_db(user_id=1)

        self.assertEqual(response.status_code, 201)
        self.assertEqual(response.json(), {})

        is_password_correct = bcrypt.checkpw(payload["password"].encode('utf-8'), user["password"].encode('utf-8'))
        self.assertTrue(is_password_correct, "The password does not match the hashed value in the database")
        self.assertTrue(uuid.UUID(user["uuid"]).version == 4, "UUID is not of version 4")

    def test_password_reset_not_confirmed(self):
        payload = {
            "unique_id": "unique_id_2",
            "password": "new_password"
        }

        response = self.api_call(payload=payload)

        self.assertEqual(response.status_code, 401)
        self.assertEqual(response.json(), {"Error": "User must be confirmed before resetting password"})

    def test_password_reset_user_deleted(self):
        payload = {
            "unique_id": "unique_id_3",
            "password": "new_password"
        }

        response = self.api_call(payload=payload)

        self.assertEqual(response.status_code, 401)
        self.assertEqual(response.json(), {"Error": "User deleted"})

    def test_password_reset_no_user(self):
        payload = {
            "unique_id": "unique_id_5",
            "password": "new_password"
        }

        response = self.api_call(payload=payload)

        self.assertEqual(response.status_code, 401)
        self.assertEqual(response.json(), {'Error': 'User not found - No row was found when one was required'})


if __name__ == '__main__':
    main()
