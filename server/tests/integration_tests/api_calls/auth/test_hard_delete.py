from unittest import TestCase, main
import requests

from server.tests.integration_tests.jwt_engine import generate_test_token, generate_test_token_expired
from server.tests.integration_tests.routing import ApiCallsSql
from server.tests.integration_tests.urls import URLs
from server.tests.integration_tests.utils.sql_db_transaction import prime_database
from server.tests.integration_tests.test_db.test_db_engine import test_dal
from sqlalchemy.sql import text


class TestHardDelete(TestCase):
    def setUp(self) -> None:
        prime_database(route=ApiCallsSql.AUTH, sql_file="core_setup.sql")
        self.password = "test"

    def tearDown(self) -> None:
        pass

    @staticmethod
    def generate_jwt(user_id) -> str:
        return generate_test_token(user_id=user_id)

    @staticmethod
    def generate_jwt_expired(user_id) -> str:
        return generate_test_token_expired(user_id=user_id)

    @classmethod
    def api_call(cls, user_id: int, expired_jwt: bool = False) -> requests.Response:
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
            url=URLs().auth + '/delete/hard/post',
            headers=headers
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

            if outcome is None:
                self.assertEqual(True, False, "entry not found in db")

    def check_not_in_db_components(self, uuid: str, model: str):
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

    def check_not_in_db_user(self, user_id: int):
        sql_query = text('SELECT * FROM "user" WHERE id = :user_id;')
        params = {
            "user_id": user_id
        }

        with test_dal.engine.connect() as connection:
            result = connection.execute(sql_query, params)
            outcome = result.fetchone()

            if outcome is None:
                return True
            else:
                self.assertEqual(True, False, "entry found in db")

    def test_hard_delete_success(self):
        response = TestHardDelete.api_call(user_id=1)
        body = response.json()

        self.assertEqual(response.status_code, 201)
        self.assertEqual(body, {})
        self.check_not_in_db_user(user_id=1)

        self.check_not_in_db_components(uuid="site_uuid_1", model="site")
        self.check_not_in_db_components(uuid="space_uuid_1", model="space")

    def test_expired_jwt(self):
        response = TestHardDelete.api_call(user_id=1, expired_jwt=True)

        self.assertEqual(response.json(), {
            "Error": "JWT Invalid"
        })
        self.assertEqual(response.status_code, 401)
        self.check_db(user_id=1)

    def test_user_not_confirmed(self):
        response = TestHardDelete.api_call(user_id=2)
        body = response.json()

        self.assertEqual(body, {"Error": "User must be confirmed before hard deleting them"})
        self.assertEqual(response.status_code, 401)
        self.check_db(user_id=1)

    def test_user_not_found(self):
        response = TestHardDelete.api_call(user_id=5)
        body = response.json()

        self.assertEqual(response.status_code, 401)
        self.assertEqual(body, {'Error': 'User not found - No row was found when one was required'})
        self.check_db(user_id=1)


if __name__ == '__main__':
    main()
