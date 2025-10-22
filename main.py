from fastapi import FastAPI
from contextlib import asynccontextmanager
from database import create_user_table
from user2 import user_router2
from user import user_router

@asynccontextmanager
async def lifespan(application: FastAPI):
    create_user_table()
    yield


app = FastAPI(lifespan=lifespan)


app.include_router(user_router2)
app.include_router(user_router)

@app.get("/")
def root():
    return {"message":"Welcome to fastapi"}