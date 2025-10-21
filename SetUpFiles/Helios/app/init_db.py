# run once, to load database schema:
# python app/init_db.py

import os
from dotenv import load_dotenv
from sqlalchemy import create_engine, text

# Load DB credentials from .env
load_dotenv()
SYNC_DATABASE_URL = os.getenv("SYNC_DATABASE_URL")
engine = create_engine(SYNC_DATABASE_URL)

def run_schema():
    with engine.connect() as connection:
        with open("schema.sql", "r") as f:
            sql = f.read()
            connection.execute(text(sql))
            print("schema.sql applied successfully.")

if __name__ == "__main__":
    run_schema()
