# FastAPI + HTML/JavaScript + MySQL CRUD Project

A beginner-friendly full-stack user management application. The browser UI is
HTML, CSS, and JavaScript. FastAPI exposes REST API endpoints. Python
functions run MySQL queries, and MySQL stores the user records.

## Features

- Create a user
- Read all users
- Read one user for editing
- Update selected fields
- Delete a user
- Validate names, email, and password
- Prevent duplicate email addresses
- Hash passwords with PBKDF2 + a random salt
- Show success and error messages without a page reload
- Use FastAPI's automatic Swagger and ReDoc documentation

## Technology stack

| Layer | Technology | Responsibility |
|---|---|---|
| Frontend | HTML, CSS, JavaScript | Form, table, navigation, and browser interactions |
| API | FastAPI, Pydantic | HTTP routes, request validation, response serialization |
| Backend logic | Python | Password hashing, email validation, database error handling |
| Database access | mysql-connector-python | Connection and parameterized SQL queries |
| Database | MySQL | Persistent `users` table |
| Server | Uvicorn | Runs the FastAPI application |

## Project structure

```text
crud-tasks-using-html-js-python-MYSQL-without-AI/
├── main.py             FastAPI routes, Pydantic models, validation, hashing
├── db.py               MySQL connection and CRUD query functions
├── init_db.py          Runs schema.sql to create the database/table
├── schema.sql          MySQL CREATE DATABASE and CREATE TABLE commands
├── requirements.txt    Python dependencies
├── .env.example        Environment variable template
├── .env                Local MySQL configuration (create this file)
└── static/
    ├── index.html      Single-page user interface
    ├── app.js          Fetch API calls and DOM behavior
    └── style.css       Responsive layout and component styles
```

## Architecture and request flow

```text
Browser
  -> HTML/CSS/JavaScript
  -> fetch("/api/users", {...})
  -> FastAPI route in main.py
  -> Pydantic validation / Python validation
  -> database function in db.py
  -> parameterized SQL
  -> MySQL users table
  -> JSON response
  -> JavaScript updates the table/form
```

For example, creating a user follows this flow:

1. The user fills in the form.
2. `app.js` builds a JSON payload.
3. `fetch()` sends `POST /api/users`.
4. FastAPI validates the JSON with `UserCreate`.
5. `main.py` validates the email and hashes the password.
6. `insert_user()` in `db.py` runs an `INSERT`.
7. MySQL stores the row.
8. FastAPI returns the created user as JSON.
9. JavaScript reloads the user table and shows a success message.

## Installation

### 1. Install prerequisites

Install:

- Python 3.10 or newer
- MySQL Server 8.x
- MySQL Command Line Client or MySQL Workbench

Confirm Python:

```bash
python --version
```

On Windows, `py --version` may be available instead.

Start the MySQL service before running the application. On Windows, MySQL
usually appears as a service or in MySQL Installer. On Linux, start the
service with your system's service manager.

### 2. Open the project folder

```bash
cd "C:\Users\admin\Nighan2 labs\crud-tasks-using-html-js-python-MYSQL-without-AI"
```

Replace the path with your own project location.

### 3. Create and activate a virtual environment

Windows PowerShell:

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
```

If PowerShell blocks activation:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\.venv\Scripts\Activate.ps1
```

Windows Command Prompt:

```cmd
py -m venv .venv
.venv\Scripts\activate.bat
```

Linux/macOS:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 4. Install dependencies

```bash
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

The dependencies are:

- FastAPI
- Uvicorn
- mysql-connector-python
- Pydantic
- python-dotenv

### 5. Configure MySQL

Create `.env` from `.env.example`:

Windows PowerShell:

```powershell
Copy-Item .env.example .env
```

Linux/macOS:

```bash
cp .env.example .env
```

Or create `.env` manually:

```env
MYSQL_HOST=localhost
MYSQL_PORT=3306
MYSQL_USER=root
MYSQL_PASSWORD=your_mysql_password
MYSQL_DATABASE=crud_python
```

Replace `your_mysql_password` with your actual MySQL password. Do not commit
`.env` to Git.

### 6. Create the database and table

Run:

```bash
python init_db.py
```

Expected output:

```text
Database 'crud_python' and table 'users' are ready.
```

`init_db.py` reads `schema.sql`, creates `crud_python` if needed, selects it,
and creates `users` if needed.

The table definition is:

```sql
CREATE TABLE IF NOT EXISTS users (
    id INT UNSIGNED NOT NULL AUTO_INCREMENT,
    firstname VARCHAR(100) NOT NULL,
    lastname VARCHAR(100) NOT NULL,
    email VARCHAR(255) NOT NULL,
    password VARCHAR(255) NOT NULL,
    PRIMARY KEY (id),
    UNIQUE KEY unique_email (email)
);
```

### 7. Run the application

```bash
uvicorn main:app --reload
```

Open:

```text
http://127.0.0.1:8000/
```

API documentation:

```text
http://127.0.0.1:8000/docs
http://127.0.0.1:8000/redoc
```

Stop the server with `Ctrl+C`.

## Implementation guide

### 1. Define API request models

`main.py` uses Pydantic models to validate incoming JSON:

```python
class UserCreate(BaseModel):
    firstname: str = Field(min_length=1, max_length=100)
    lastname: str = Field(min_length=1, max_length=100)
    email: str = Field(min_length=3, max_length=255)
    password: str = Field(min_length=6, max_length=200)
```

FastAPI automatically returns HTTP 422 for invalid request data.

### 2. Create the API routes

The REST routes are:

| Operation | Method | URL |
|---|---|---|
| Create | POST | `/api/users` |
| Read all | GET | `/api/users` |
| Read one | GET | `/api/users/{id}` |
| Update | PUT | `/api/users/{id}` |
| Delete | DELETE | `/api/users/{id}` |

Example create route:

```python
@app.post("/api/users", status_code=status.HTTP_201_CREATED)
def create_user(data: UserCreate):
    validate_email(data.email)
    user_id = insert_user(
        data.firstname.strip(),
        data.lastname.strip(),
        data.email.strip().lower(),
        hash_password(data.password),
    )
    return find_user_by_id(user_id)
```

### 3. Hash passwords

The application never stores a plain-text password:

```python
def hash_password(password):
    salt = secrets.token_hex(16)
    digest = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode("utf-8"),
        salt.encode("utf-8"),
        100_000,
    ).hex()
    return f"pbkdf2_sha256$100000${salt}${digest}"
```

The stored value contains the algorithm, iteration count, random salt, and
digest. This project demonstrates password hashing but does not implement
login/password verification.

### 4. Use parameterized SQL

`db.py` uses `%s` placeholders:

```python
cursor.execute(
    "SELECT id, firstname, lastname, email "
    "FROM users WHERE id = %s",
    (user_id,),
)
```

The MySQL driver safely substitutes the value. Do not build SQL with
`f"... {user_input} ..."` because that can allow SQL injection.

### 5. Implement CRUD database functions

```python
def insert_user(firstname, lastname, email, password_hash):
    connection = get_connection()
    try:
        cursor = connection.cursor()
        cursor.execute(
            "INSERT INTO users (firstname, lastname, email, password) "
            "VALUES (%s, %s, %s, %s)",
            (firstname, lastname, email, password_hash),
        )
        connection.commit()
        return cursor.lastrowid
    finally:
        connection.close()
```

`find_all_users()` reads all users. `find_user_by_id()` reads one user.
`update_user()` dynamically builds an `UPDATE` from supplied fields.
`delete_user()` removes one row.

### 6. Send requests from JavaScript

The browser uses `fetch()`:

```javascript
async function api(path, options = {}) {
    const response = await fetch(path, {
        headers: { "Content-Type": "application/json" },
        ...options,
    });
    const data = await response.json().catch(() => ({}));
    if (!response.ok) {
        throw new Error(data.detail || `Request failed (${response.status}).`);
    }
    return data;
}
```

Create example:

```javascript
await api("/api/users", {
    method: "POST",
    body: JSON.stringify({
        firstname: "Aniket",
        lastname: "Halladamal",
        email: "aniket@example.com",
        password: "secret123",
    }),
});
```

Update example:

```javascript
await api("/api/users/1", {
    method: "PUT",
    body: JSON.stringify({
        firstname: "New Name",
    }),
});
```

Delete example:

```javascript
await api("/api/users/1", {
    method: "DELETE",
});
```

### 7. Update the UI without reload

After a successful create/update/delete operation, JavaScript calls
`loadUsers()` to run `GET /api/users` and rebuild the table. It also uses
`showMessage()` to display success/error feedback.

The table uses `escapeHtml()` before inserting database values, which prevents
stored values from being interpreted as HTML.

## API examples

Create:

```json
{
  "firstname": "Aniket",
  "lastname": "Halladamal",
  "email": "aniket@example.com",
  "password": "secret123"
}
```

Update one field:

```json
{
  "firstname": "New Name"
}
```

Create response:

```json
{
  "id": 1,
  "firstname": "Aniket",
  "lastname": "Halladamal",
  "email": "aniket@example.com"
}
```

The API does not return the password hash.

## MySQL debugging commands

```sql
SHOW DATABASES;
USE crud_python;
SHOW TABLES;
DESCRIBE users;
SELECT * FROM users;
SELECT id, firstname, lastname, email FROM users;
SELECT * FROM users WHERE email = 'test@example.com';
DELETE FROM users WHERE id = 1;
```

`DELETE FROM users WHERE id = 1;` permanently removes that row. Use it only
when you intentionally want to delete the record.

## Troubleshooting

### Access denied

Check `MYSQL_USER` and `MYSQL_PASSWORD` in `.env`. Test the password with
MySQL Command Line Client.

### Unknown database

Run:

```bash
python init_db.py
```

### Table does not exist

Run `python init_db.py`, or execute `schema.sql` in MySQL Workbench.

### MySQL error 1045

The username or password is incorrect.

### MySQL error 2003

The MySQL server is not running, the host/port is wrong, or the server cannot
be reached.

### Duplicate email / error 1062

The `email` column is unique. Use another email or update the existing row.

### ModuleNotFoundError

Activate the virtual environment and install dependencies:

```bash
python -m pip install -r requirements.txt
```

### Browser does not update

Open browser developer tools with `F12`. Check Console and Network. Confirm
`GET /api/users` returns status 200 and inspect the FastAPI terminal for
database errors.

## Security notes

- Keep `.env` private.
- Use parameterized SQL.
- Validate input on the server, even when browser validation exists.
- Hash passwords before storage.
- Use HTTPS in production.
- Use a production-grade password hashing library/algorithm for real accounts.
- Add authentication and authorization before exposing the API publicly.
- Add rate limiting, CORS rules, and secure secret management for production.

## Further learning

After understanding this project, try:

- Add login and JWT/session authentication.
- Add pagination and search.
- Add database migrations.
- Add automated pytest tests.
- Add an ORM such as SQLAlchemy.
- Add Docker Compose for MySQL + FastAPI.
- Deploy FastAPI behind a production ASGI server and reverse proxy.
