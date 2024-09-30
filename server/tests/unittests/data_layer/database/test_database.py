import os
from unittest import TestCase, main
from unittest.mock import patch
import importlib


class TestDbEngine(TestCase):
    @patch("sqlalchemy.create_engine")
    @patch("sqlalchemy.ext.declarative.declarative_base")
    @patch("sqlalchemy.orm.sessionmaker")
    @patch("sqlalchemy.orm.scoped_session")
    def setUp(self, mock_scoped_session, mock_sessionmaker, mock_declarative_base, mock_create_engine) -> None:
        self.url = "mock://testdb"
        os.environ["ENVIRONMENT_CONFIG"] = "TRUE"
        os.environ["DATABASE_URL"] = self.url

        self.mock_scoped_session = mock_scoped_session
        self.mock_sessionmaker = mock_sessionmaker
        self.mock_declarative_base = mock_declarative_base
        self.mock_create_engine = mock_create_engine

        # Import and reset dal for each test
        import data_layer.database
        importlib.reload(data_layer.database)
        self.test = data_layer.database.dal

    def tearDown(self) -> None:
        pass

    def test_init(self):
        self.assertIsNone(self.test.engine)
        self.assertIsNone(self.test.session)
        self.assertIsNone(self.test.url)

    def test_init_app(self):
        self.test.init_app()
        self.assertEqual(self.test.url, self.url)
        self.mock_create_engine.assert_called_once_with(
            self.url,
            echo=True,
            pool_recycle=3600,
            pool_size=2,
            max_overflow=1,
            connect_args={"connect_timeout": 5}
        )
        self.mock_sessionmaker.assert_called_once_with(bind=self.mock_create_engine.return_value)
        self.mock_scoped_session.assert_called_once()

    def test_create_all(self):
        self.test.engine = self.mock_create_engine.return_value
        self.test.create_all()
        self.test.BASE.metadata.create_all.assert_called_once_with(self.test.engine)


if __name__ == "__main__":
    main()