
import os
from pathlib import Path

import psycopg
from dotenv import load_dotenv


BASE_DIR = Path(__file__).resolve().parent

load_dotenv(BASE_DIR / ".env")

print("===== POSTGRESQL CONNECTION TEST =====")

try:

    with psycopg.connect(
            host=os.getenv("POSTGRES_HOST"),
            port=os.getenv("POSTGRES_PORT"),
            dbname=os.getenv("POSTGRES_DB"),
            user=os.getenv("POSTGRES_USER"),
            password=os.getenv("POSTGRES_PASSWORD"),
            connect_timeout=10
    ) as connection:

        with connection.cursor() as cursor:

            cursor.execute("SELECT current_database(), current_user;")

            database, user = cursor.fetchone()

            print("Database:", database)
            print("Connected user:", user)

            cursor.execute("""
                           SELECT table_name
                           FROM information_schema.tables
                           WHERE table_schema = 'public'
                           ORDER BY table_name;
                           """)

            print("\nAvailable tables:")

            for row in cursor.fetchall():
                print("-", row[0])

    print("\nPostgreSQL connection successful.")

except Exception as error:

    print("Database connection failed:")
    print(error)

    raise
