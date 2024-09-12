import unittest
from database import dal
from app import app
from models.model_definition.card import Card
from models.model_definition.block import Block
from models.model_definition.page import Page
from models.model_definition.site import Site


class BaseTestCase(unittest.TestCase):
    def setUp(self):
        self.app = app
        self.client = self.app.test_client()
        self.app_context = self.app.app_context()
        self.app_context.push()

        # Clear the database and recreate tables
        dal.BASE.metadata.drop_all(bind=dal.engine, tables=[Block.__table__])
        dal.BASE.metadata.drop_all(bind=dal.engine, tables=[Card.__table__])
        dal.BASE.metadata.drop_all(bind=dal.engine, tables=[Page.__table__])
        dal.BASE.metadata.drop_all(bind=dal.engine, tables=[Site.__table__])
        dal.BASE.metadata.create_all(bind=dal.engine)

    def tearDown(self):
        # dal.session.remove()
        # self.app_context.pop()
        pass