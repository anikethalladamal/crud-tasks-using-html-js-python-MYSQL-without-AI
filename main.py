import hashlib
import re
import secrets
from pathlib import Path

import mysql.connector
from fastapi import FastAPI, HTTPException, status
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, ConfigDict, Field

from db import delete_user, find_all_users, find_user_by_id, insert_user, update_user


BASE_DIR = Path(__file__).resolve().parent
STATIC_DIR = BASE_DIR / "static"
EMAIL_PATTERN = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


class UserCreate(BaseModel):
    firstname: str = Field(min_length=1, max_length=100)
    lastname: str = Field(min_length=1, max_length=100)
    email: str = Field(min_length=3, max_length=255)
    password: str = Field(min_length=6, max_length=200)


class UserUpdate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    firstname: str | None = Field(default=None, min_length=1, max_length=100)
    lastname: str | None = Field(default=None, min_length=1, max_length=100)
    email: str | None = Field(default=None, min_length=3, max_length=255)
    password: str | None = Field(default=None, min_length=6, max_length=200)


app = FastAPI(title="CRUD Users API")
app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")


def hash_password(password):
    """Hash a password with PBKDF2 and a random salt."""
    salt = secrets.token_hex(16)
    digest = hashlib.pbkdf2_hmac(
        "sha256", password.encode("utf-8"), salt.encode("utf-8"), 100_000
    ).hex()
    return f"pbkdf2_sha256$100000${salt}${digest}"


def validate_email(email):
    if not EMAIL_PATTERN.match(email):
        raise HTTPException(status_code=422, detail="Enter a valid email address.")


def database_error(error):
    if error.errno == 1062:
        raise HTTPException(status_code=409, detail="This email already exists.")
    raise HTTPException(
        status_code=500,
        detail=f"MySQL error {error.errno}: {error.msg}",
    )

    
@app.get("/")
def home():
    return FileResponse(STATIC_DIR / "index.html")



@app.get("/api/users")

def read_users():
    try:
        return find_all_users()
    except mysql.connector.Error as error:
        database_error(error)


@app.get("/api/users/{user_id}")
def read_user(user_id: int):
    try:
        user = find_user_by_id(user_id)
    except mysql.connector.Error as error:
        database_error(error)
    if user is None:
        raise HTTPException(status_code=404, detail="User not found.")
    return user


@app.post("/api/users", status_code=status.HTTP_201_CREATED)
def create_user(data: UserCreate):
    validate_email(data.email)
    try:
        user_id = insert_user(
            data.firstname.strip(),
            data.lastname.strip(),
            data.email.strip().lower(),
            hash_password(data.password),
        )

    except mysql.connector.Error as error:
        database_error(error)
    return find_user_by_id(user_id)
   


@app.put("/api/users/{user_id}")
def edit_user(user_id: int, data: UserUpdate):
    fields = data.model_dump(exclude_unset=True)
    if not fields:
        raise HTTPException(status_code=422, detail="No fields were supplied.")

    if "email" in fields:
        validate_email(fields["email"])
        fields["email"] = fields["email"].strip().lower()
    if "firstname" in fields:
        fields["firstname"] = fields["firstname"].strip()
    if "lastname" in fields:
        fields["lastname"] = fields["lastname"].strip()
    if "password" in fields:
        fields["password"] = hash_password(fields["password"])

    try:
        updated = update_user(user_id, fields)
    except mysql.connector.Error as error:
        database_error(error)
    if not updated:
        raise HTTPException(status_code=404, detail="User not found.")
    return find_user_by_id(user_id)


@app.delete("/api/users/{user_id}")
def remove_user(user_id: int):
    try:
        deleted = delete_user(user_id)
    except mysql.connector.Error as error:
        database_error(error)
    if not deleted:
        raise HTTPException(status_code=404, detail="User not found.")
    return {"message": "User deleted."}


@app.get("/{full_path:path}")
def frontend_fallback(full_path: str):
    """Serve the single page for frontend URLs; keep API URLs as JSON 404s."""
    if full_path == "api" or full_path.startswith("api/"):
        return JSONResponse(
            status_code=404,
            content={"detail": "API route not found."},
        )
    return FileResponse(STATIC_DIR / "index.html")

