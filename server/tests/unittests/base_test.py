import unittest
from database import dal
from app import app


class BaseTestCase(unittest.TestCase):
    def setUp(self):
        self.app = app
        self.client = self.app.test_client()
        self.app_context = self.app.app_context()
        self.app_context.push()

        # Clear the database and recreate tables
        dal.BASE.metadata.drop_all(bind=dal.engine)
        dal.BASE.metadata.create_all(bind=dal.engine)

    def tearDown(self):
        # dal.session.remove()
        # self.app_context.pop()
        pass