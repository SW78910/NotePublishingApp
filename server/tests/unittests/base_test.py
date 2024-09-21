import unittest
from data_layer.database import dal
from app import app
from data_layer.models.model_definition import Card
from data_layer.models.model_definition import Block
from data_layer.models.model_definition import Page
from data_layer.models.model_definition import Site
from data_layer.models.model_definition import User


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
        dal.BASE.metadata.drop_all(bind=dal.engine, tables=[User.__table__])
        dal.BASE.metadata.create_all(bind=dal.engine)

    def tearDown(self):
        # dal.session.remove()
        # self.app_context.pop()
        pass