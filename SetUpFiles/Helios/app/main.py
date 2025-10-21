# # Below is to check for connecting database connection:
# import asyncio
# from app.database import database

# async def test_db_connection():
#     try:
#         await database.connect()
#         print("Successfully connected to the database.")
#         await database.disconnect()
#     except Exception as e:
#         print("Failed to connect to the database:", e)

# if __name__ == "__main__":
#     asyncio.run(test_db_connection())

# # Run with:
# # python -m app.main

##################################################################

# # To start up the application
from fastapi import FastAPI
from app.database import database

app = FastAPI()

@app.on_event("startup")
async def startup():
    await database.connect()

@app.on_event("shutdown")
async def shutdown():
    await database.disconnect()

@app.get("/")
async def root():
    return {"message": "FastAPI is running with PostgreSQL"}

# Run with:
# uvicorn app.main:app --reload
# You can check in http://127.0.0.1:8000 or whatever Uvicorn is running on in the command prompt