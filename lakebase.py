import base64
import os
from contextlib import contextmanager

import psycopg2
from psycopg2.extras import RealDictCursor

from databricks.sdk import WorkspaceClient


# ============================================================
# DATABRICKS WORKSPACE CLIENT
# ============================================================

workspace_client = WorkspaceClient()


# ============================================================
# SECRET CONFIGURATION
# ============================================================

SECRET_SCOPE = os.environ.get(
    "LAKEBASE_SECRET_SCOPE",
    "database"
)

SECRET_KEY = os.environ.get(
    "LAKEBASE_SECRET_KEY",
    "lakebase-url"
)


# ============================================================
# GET LAKEBASE URL FROM SECRET
# ============================================================

def get_lakebase_url():

    secret = workspace_client.secrets.get_secret(
        scope=SECRET_SCOPE,
        key=SECRET_KEY
    )

    # Databricks returns secret.value as base64 encoded data.
    lakebase_url = base64.b64decode(
        secret.value
    ).decode("utf-8")

    return lakebase_url


# ============================================================
# DATABASE CONNECTION
# ============================================================

@contextmanager
def get_connection():

    lakebase_url = get_lakebase_url()

    connection = psycopg2.connect(
        lakebase_url,
        cursor_factory=RealDictCursor
    )

    try:

        yield connection

    finally:

        connection.close()


# ============================================================
# SELECT QUERY
# ============================================================

def run_query(sql, params=None):

    with get_connection() as connection:

        with connection.cursor() as cursor:

            cursor.execute(
                sql,
                params or ()
            )

            return cursor.fetchall()


# ============================================================
# SELECT ONE ROW
# ============================================================

def run_query_one(sql, params=None):

    with get_connection() as connection:

        with connection.cursor() as cursor:

            cursor.execute(
                sql,
                params or ()
            )

            return cursor.fetchone()


# ============================================================
# INSERT / UPDATE / DELETE
# ============================================================

def run_write(sql, params=None):

    with get_connection() as connection:

        with connection.cursor() as cursor:

            cursor.execute(
                sql,
                params or ()
            )


            if cursor.description:

                rows = cursor.fetchall()

            else:

                rows = []


            connection.commit()

            return rows