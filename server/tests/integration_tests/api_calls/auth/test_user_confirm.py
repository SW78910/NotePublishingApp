import json
from unittest import TestCase, main
import requests

from server.tests.integration_tests.jwt_engine import decode_jwt, SecretKey
from server.tests.integration_tests.routing import ApiCallsSql
from server.tests.integration_tests.urls import URLs
from server.tests.integration_tests.utils.sql_db_transaction import prime_database
from server.tests.integration_tests.test_db.test_db_engine import test_dal
from sqlalchemy.sql import text


class TestUserConfirm(TestCase):

    def setUp(self) -> None:
        prime_database(route=ApiCallsSql.AUTH, sql_file="core_setup.sql")
        self.password = "test"

    def tearDown(self) -> None:
        pass

    @staticmethod
    def api_call(payload: dict) -> requests.Response:
        return requests.post(
            url=URLs().auth + '/confirm/post',
            headers={'Content-Type': 'application/json'},
            data=json.dumps(payload, indent=4)
        )

    @staticmethod
    def extract_tokens(body: dict) -> tuple:
        extracted_jwt = decode_jwt(token=body["jwt"], secret_key=SecretKey.SECRET.value)
        return extracted_jwt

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
                self.assertNotEqual(outcome["uuid"], "unique_id_2")
                self.assertEqual(outcome["confirmed"], True)
            else:
                self.assertEqual(True, False, "entry not found in db")

    def test_confirm_success(self):
        payload = {
            "unique_id": "unique_id_2"
        }
        response = self.api_call(payload=payload)
        body = response.json()

        self.assertEqual(201, response.status_code)
        self.assertEqual(body, {})
        self.check_db(user_id=2)

    def test_confirm_user_already_confirmed(self):
        payload = {
            "unique_id": "unique_id_1"
        }
        response = self.api_call(payload=payload)
        body = response.json()

        self.assertEqual(401, response.status_code)
        self.assertEqual(body, {"Error": "User already confirmed"})

    def test_confirm_user_deleted(self):
        payload = {
            "unique_id": "unique_id_3"
        }
        response = self.api_call(payload=payload)
        body = response.json()

        self.assertEqual(401, response.status_code)
        self.assertEqual(body, {"Error": "User deleted"})

    def test_confirm_user_not_found(self):
        payload = {
            "unique_id": "unique_id_5"
        }

        response = self.api_call(payload=payload)
        body = response.json()

        self.assertEqual(response.status_code, 401)
        self.assertEqual(body, {'Error': 'User not found - No row was found when one was required'})


if __name__ == '__main__':
    main()
