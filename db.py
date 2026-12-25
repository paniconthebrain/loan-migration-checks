"""Connections to the three databases. Each one retries while its container starts."""
import time

import psycopg
import pymssql
import pymysql

PASSWORD = "Local_only_1"  # same as docker-compose.yml, local containers only


def _retry(connect, name, tries=60):
    for attempt in range(tries):
        try:
            return connect()
        except Exception as error:
            if attempt == tries - 1:
                raise RuntimeError(f"{name} did not start: {error}") from error
            time.sleep(2)


def mssql():
    def connect(database, **options):
        return pymssql.connect(server="127.0.0.1", port="1433", user="sa",
                               password=PASSWORD, database=database, **options)

    # CREATE DATABASE cannot run inside a transaction, so autocommit is on here.
    admin = _retry(lambda: connect("master", autocommit=True), "MSSQL")
    admin.cursor().execute("IF DB_ID('legacy') IS NULL CREATE DATABASE legacy")
    admin.close()
    return _retry(lambda: connect("legacy"), "MSSQL")


def mysql():
    return _retry(lambda: pymysql.connect(host="127.0.0.1", user="root",
                                          password=PASSWORD, database="legacy"), "MySQL")


def postgres():
    return _retry(lambda: psycopg.connect(host="127.0.0.1", user="postgres",
                                          password=PASSWORD, dbname="loans"), "PostgreSQL")
