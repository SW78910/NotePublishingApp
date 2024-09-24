from unittest import TestCase, main
from app import app


class TestApp(TestCase):

    def setUp(self):
        pass

    def tearDown(self) -> None:
        pass

    def test_home(self):
        with app.test_client() as app_test:
            req = app_test.get("/")
            self.assertEqual(req.status_code, 200)
            self.assertEqual(req.get_data(as_text=True), "This is the core server")


if __name__ == "__main__":
    main()