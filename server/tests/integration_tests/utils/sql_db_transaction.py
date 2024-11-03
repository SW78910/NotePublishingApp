import os

import sqlalchemy
from server.tests.integration_tests.test_db.test_db_engine import test_dal
from server.tests.integration_tests.routing import ApiCallsSql


def run_sql_file(engine, file_path):
    """
    This function runs a sql file in the database.
    Args:
        engine (sqlalchemy.create_engine.return_value): connection to DB
        file_path (str): path to sql file
    """
    with engine.connect() as connection:
        # Begin a transaction
        with connection.begin() as transaction:
            # Read the SQL file
            with open(file_path, 'r') as file:
                raw_sql = file.read()

            # Execute the SQL
            connection.execute(sqlalchemy.text(raw_sql))

            # Commit the transaction
            transaction.commit()


def wipe_database(engine):
    """
    This function wipes the database.
    Args:
        engine (sqlalchemy.create_engine.return_value): connection to DB
    """
    current_file_path = os.path.abspath(__file__)
    current_dir = os.path.dirname(current_file_path)
    sql_file_path = os.path.join(current_dir, 'wipe_db.sql')
    run_sql_file(engine, sql_file_path)


def prime_database(route: ApiCallsSql, sql_file: str) -> None:
    """
    This function primes the database which is wiping the database and then running the sql file.

    :param route: the route to the API calls collections
    :param sql_file: the name of the SQL file to run after the database is wiped

    :return: None
    """
    path = os.path.join(route.value, sql_file)
    wipe_database(engine=test_dal.engine)
    run_sql_file(engine=test_dal.engine, file_path=path)
