#This is for the app to access database

import os
from dotenv import load_dotenv
from databases import Database
from sqlalchemy import create_engine, MetaData

# Load environment variables
load_dotenv()

# Async (for FastAPI usage)
ASYNC_DATABASE_URL = os.getenv("ASYNC_DATABASE_URL")
database = Database(ASYNC_DATABASE_URL)

# Sync (for schema setup)
SYNC_DATABASE_URL = os.getenv("SYNC_DATABASE_URL")
engine = create_engine(SYNC_DATABASE_URL)