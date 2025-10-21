# run once, to load database schema:
# python app/models/init_db.py

from sqlalchemy import create_engine
from schema import Base  
import os
from dotenv import load_dotenv
from pathlib import Path


env_path = Path(__file__).resolve().parent.parent.parent / '.env'
load_dotenv(dotenv_path=env_path)
SYNC_DATABASE_URL = os.getenv("SYNC_DATABASE_URL")
engine = create_engine(SYNC_DATABASE_URL)

def create_tables():
    Base.metadata.create_all(engine)
    print("Tables created successfully")

if __name__ == "__main__":
    create_tables()
