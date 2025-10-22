from typing import Any
from fastapi import APIRouter, Depends, HTTPException
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
import os
from dotenv import load_dotenv
from pydantic import BaseModel
from pwdlib import PasswordHash
import jwt
from datetime import datetime, timedelta
from database import get_db

user_router = APIRouter()


class User(BaseModel):
    username: str
    email: str
    password: str


class Userlogin(BaseModel):
    username: str
    password: str


load_dotenv()


# JWT secret and expiration
JWT_SECRET = str(os.getenv("secret_key"))
JWT_ALGORITHM = 'HS256'
JWT_EXP_DELTA_SECONDS = 3600


@user_router.post("/signup")  # method for user signup.
async def signup(user: User, db:Any = Depends(get_db)):
    password_hash = PasswordHash.recommended()
    hashed_password = password_hash.hash(user.password)
    if db:
        cur = db.cursor()
        cur.execute("select id from users where username = %s or email = %s", (user.username, user.email,))
        if cur.fetchone():
            return {"Message": "User already exists in database"}
        else:
            cur.execute('''insert into users (username, email, password) values(%s, %s, %s)''',
                        (user.username, user.email, hashed_password,))
            db.commit()
            db.close()
            return {"message": "Sign up successfully"}
    else:
        return {"Error": "unable to connect to database"}


@user_router.post("/signin")
async def signin(user: Userlogin, db:Any = Depends(get_db)):
    password_hash = PasswordHash.recommended()
    try:
        cur = db.cursor()
        cur.execute("select * from users where username = %s", (user.username,))
        db_user = cur.fetchone()
        if not db_user:
            raise HTTPException(401, "Incorrect username or password")
        if not password_hash.verify(user.password, db_user['password']):
            raise HTTPException(401, "Incorrect username or password")
        # Generate json web token
        payload = {
            "id": db_user["id"],
            "exp": datetime.now() + timedelta(seconds=JWT_EXP_DELTA_SECONDS)
        }
        token = jwt.encode(payload, JWT_SECRET, algorithm=JWT_ALGORITHM)
    finally:
        db.close()
    return {"token": token}


security = HTTPBearer()


def get_current_user(token: HTTPAuthorizationCredentials = Depends(security)):
    try:
        payload = jwt.decode(token.credentials, JWT_SECRET, algorithms=JWT_ALGORITHM)
        user_id = payload.get("id")
        if user_id is None:
            raise HTTPException(401, "Invalid authentication")
    except jwt.PyJWKError:
        raise HTTPException(401, "Invalid authentication")
    return user_id


@user_router.get('/protected')
def protected_route(user_id: int = Depends(get_current_user)):
    if user_id:
        return {"message": f"hello user {user_id}. You are authorized."}
    return None
