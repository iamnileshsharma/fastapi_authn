from pwdlib import PasswordHash
import secrets

password_hash=PasswordHash.recommended()
secret_key=secrets.token_hex(64)
print(secret_key)
plain_password="@123"
hashed_password=password_hash.hash(plain_password)

print(password_hash.verify("@123", hashed_password))


# @user_router2.post("/login")
# def login(user: UserLogin, db: Any = Depends(get_db)):
#     password_hash = PasswordHash.recommended()
#     cur = db.cursor()
#     try:
#         cur.execute("SELECT * FROM users WHERE username = %s", [user.username])
#         db_user = cur.fetchone()
#         if db_user is None:
#             raise HTTPException(status_code=404, detail="User not found")
#         if not password_hash.verify(user.password, db_user["password"]):
#             raise HTTPException(status_code=401, detail="Incorrect username or password")
#         payload = {
#             "id": db_user["id"],
#             "exp": datetime.now() + timedelta(seconds=3600),
#         }
#         load_dotenv()
#         token = jwt.encode(payload, str(os.getenv('secret_key')), algorithm="HS256")
#     finally:
#         cur.close()
#     return {"token": token}