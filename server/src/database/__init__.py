"""File creates the database engine"""
from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import scoped_session, sessionmaker
from flask import current_app
from flask_sqlalchemy import SQLAlchemy


class DbEngine:
    """
    This class manages the connection to the database.

    Attributes:
        engine (sqlalchemy.create_engine.return_value): connection to DB
        session (sqlalchemy.orm.sessionmaker.return_value): manages game_sessions with database
    """
    BASE = declarative_base()

    def __init__(self):
        self.engine = None
        self.session = None
        self.url = None

    def init_app(self, app):
        self.url = app.config['DATABASE_URL']
        self.engine = create_engine(
            self.url,
            echo=True,
            pool_recycle=3600,
            pool_size=2,
            max_overflow=1,
            connect_args={"connect_timeout": 5},
        )
        self.session = scoped_session(
            sessionmaker(bind=self.engine),
            scopefunc=lambda: None
        )

    def create_all(self):
        self.BASE.metadata.create_all(self.engine)


# Create an instance of the DbEngine() that is imported by the app.
dal = DbEngine()

