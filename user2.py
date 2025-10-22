import os
from fastapi import APIRouter, Depends, HTTPException, status
from dotenv import load_dotenv
from typing import Any
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer, OAuth2PasswordBearer, OAuth2PasswordRequestForm
from pydantic import BaseModel
from database import get_db
from pwdlib import PasswordHash
import jwt
from jwt.exceptions import ExpiredSignatureError, InvalidTokenError
from datetime import datetime, timedelta, timezone

user_router2 = APIRouter()

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/token")


def verify_password(plain_password, hashed_password):
    password_hash = PasswordHash.recommended()
    return password_hash.verify(plain_password, hashed_password)


def get_user(username: str, db) -> dict:
    cur = db.cursor()
    try:
        cur.execute("SELECT * FROM users WHERE username = %s", (username,))
        db_user = cur.fetchone()
        if not db_user:
            raise HTTPException(status_code=404, detail="User not found")
        return db_user
    except Exception as e:
        return {"Error": str(e)}
    finally:
        cur.close()


def authenticate_user(username, password, db) -> bool:
    user = get_user(username, db)
    if not user:
        return False
    return verify_password(password, user["password"])


class User(BaseModel):  #signup user model
    username: str
    email: str
    password: str


class UserLogin(BaseModel):
    username: str
    password: str


@user_router2.post('/token')
async def login_for_access_token(form_data: OAuth2PasswordRequestForm = Depends(), db: Any = Depends(get_db)):
    if authenticate_user(form_data.username, form_data.password, db):
        user = get_user(form_data.username, db)
        if not user:
            raise HTTPException(status_code=401, detail="Incorrect username or password")
        payload = {
            "id": user["id"],
            "exp": datetime.now(timezone.utc) + timedelta(seconds=3600),
        }
        jwt_token = jwt.encode(payload, os.getenv("secret_key"), algorithm="HS256")
        return {"access_token": jwt_token, "token_type": "bearer"}
    return None


@user_router2.post("/signup2")
def signup(user: User, db: Any = Depends(get_db)):
    password_hash = PasswordHash.recommended()
    hashed_password = password_hash.hash(user.password)
    cur = db.cursor()
    try:
        cur.execute("SELECT * FROM users WHERE email = %s OR username = %s", [user.email, user.username])
        data = cur.fetchone()
        if data is None:
            cur.execute("INSERT INTO users (username, email, password) VALUES (%s, %s, %s)",
                        (user.username, user.email, hashed_password))
            db.commit()
            return {"Message": "User Sign up successful"}
        else:
            return {"Error": "User already exists"}
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=400, detail=str(e))
    finally:
        cur.close()



security = HTTPBearer()


def decode_token(token: HTTPAuthorizationCredentials = Depends(security)):
    load_dotenv()
    try:
        secret_key = os.getenv("secret_key")
        if not secret_key:
            raise HTTPException(status_code=401, detail="Incorrect secret key")
        payload=jwt.decode(token.credentials, secret_key, algorithms=["HS256"])
        if not payload:
            raise HTTPException(status_code=401, detail="Invalid token")
    except ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Expired token", headers={"WWW-Authenticate": "Bearer"})
    except InvalidTokenError as e:
        raise HTTPException(status_code=401, detail= "Invalid Token"+str(e), headers={"WWW-Authenticate": "Bearer"})
    return payload["id"]


@user_router2.get("/home")
async def home(user_id: int = Depends(decode_token), db=Depends(get_db)):
    cursor = db.cursor()
    if user_id:
        try:
            cursor.execute("SELECT id, username, email FROM users WHERE id = %s", [user_id])
            data = cursor.fetchone()
            if data is None:
                raise HTTPException(status_code=404, detail="User not found")
            return {"User": data}
        except Exception as e:
            raise HTTPException(status_code=400, detail=str(e))
    return None
