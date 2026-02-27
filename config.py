# config.py

import os
import mysql.connector
from dotenv import load_dotenv

# Load variables from .env
load_dotenv()


def get_db_connection():
    """
    Creates and returns MySQL DB connection
    using environment variables.
    """

    try:
        connection = mysql.connector.connect(
            host=os.getenv("DB_HOST"),
            user=os.getenv("DB_USER"),
            password=os.getenv("DB_PASSWORD"),
            database=os.getenv("DB_NAME"),
            autocommit=False
        )

        return connection

    except mysql.connector.Error as err:
        print(f"Database Connection Error: {err}")
        raise