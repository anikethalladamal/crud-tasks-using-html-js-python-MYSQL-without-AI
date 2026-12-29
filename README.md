# FastAPI User CRUD with HTML, JavaScript, Python, and MySQL

A single-page CRUD application for managing users. The browser uses HTML,
JavaScript, and CSS. FastAPI provides the REST API. Python functions handle
MySQL work. MySQL stores the users.

## About this CRUD task

- CRUD means Create, Read, Update, and Delete user records.
- The browser displays a single-page interface for managing users.
- Create adds a new user through a POST API request.
- Read loads all users or one selected user through GET requests.
- Update changes selected user details through a PUT API request.
- Delete removes a selected user through a DELETE API request.
- FastAPI receives browser requests and validates the submitted data.
- Python functions execute MySQL queries for every CRUD operation.
- MySQL stores user details in the `users` table.
- The `id` column uniquely identifies each user record.
- Email addresses must be unique in the database.
- Passwords are hashed with PBKDF2 before they are saved.
- The JavaScript `fetch` function sends JSON data to the API.
- Successful operations update the user table without reloading the page.
- Errors are shown to the user through browser messages.

The database is `crud_python`. The table is `users`. The table columns are:

```text
id, firstname, lastname, email, password
```

`id` is an auto-increment primary key. `email` is unique. Passwords are
stored as PBKDF2 hashes, never as plain text.

## Project files

```text
main.py             FastAPI routes, validation, password hashing, HTML response
db.py               Simple Python functions that run MySQL commands
init_db.py          Runs schema.sql to create the database and table
schema.sql          Easy-to-read MySQL CREATE DATABASE/TABLE commands
static/index.html   Single-page user interface
static/app.js       Browser fetch calls for all CRUD operations
static/style.css    Responsive one-page layout and navigation
.env.example        Copy this to .env and add your MySQL password
requirements.txt    Python packages
```

## 1. Install MySQL

Install MySQL Server and MySQL Command Line Client. Start the MySQL service.
Remember the MySQL `root` password you chose during installation.

On Windows, MySQL may also be available from the Start menu as MySQL 8.x
Command Line Client. Use that client when the `mysql` command is not on
`PATH`.

## 2. Create a Python virtual environment

Open a terminal in this project folder.

### Windows PowerShell

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

If PowerShell blocks activation, run:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\.venv\Scripts\Activate.ps1
```

### Windows Command Prompt

```cmd
py -m venv .venv
.venv\Scripts\activate.bat
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

### Linux or macOS

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

## 3. Configure MySQL

Copy `.env.example` to `.env`.

Windows PowerShell:

```powershell
Copy-Item .env.example .env
```

Linux/macOS:

```bash
cp .env.example .env
```

Open `.env` and set your values:

```env
MYSQL_HOST=localhost
MYSQL_PORT=3306
MYSQL_USER=root
MYSQL_PASSWORD=your_mysql_password
MYSQL_DATABASE=crud_python
```

Keep `MYSQL_DATABASE=crud_python`. The database name is used by the Python
connection and by `schema.sql`.

## 4. Create the database and table

The easiest method runs `init_db.py`, which reads `schema.sql`:

```bash
python init_db.py
```

You should see:

```text
Database 'crud_python' and table 'users' are ready.
```

### Optional: run the MySQL commands directly

Open MySQL:

```bash
mysql -u root -p
```

Enter your MySQL password. Then run these easy-to-read commands:

```sql
CREATE DATABASE IF NOT EXISTS crud_python;
USE crud_python;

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

Useful commands for debugging:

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

The `DELETE` command permanently removes that one user. Use it only when you
intend to remove the row.

## 5. Run the FastAPI project

```bash
uvicorn main:app --reload
```

Open:

```text
http://127.0.0.1:8000/
```

The single page contains Create, Users, Edit, Delete, and Refresh operations.
The Create and Users navigation links use page anchors, so they stay on the
same page.

FastAPI documentation:

```text
http://127.0.0.1:8000/docs
http://127.0.0.1:8000/redoc
```

Stop the server with `Ctrl+C`.

## CRUD operations

The browser performs these operations automatically:

| Operation | Method | URL | Purpose |
|---|---|---|---|
| Create | POST | `/api/users` | Add a user |
| Read all | GET | `/api/users` | List users |
| Read one | GET | `/api/users/{id}` | Load one user for editing |
| Update | PUT | `/api/users/{id}` | Change one or more fields |
| Delete | DELETE | `/api/users/{id}` | Remove one user |

Example JSON for create:

```json
{
  "firstname": "Aniket",
  "lastname": "Halladamal",
  "email": "aniket@example.com",
  "password": "secret123"
}
```

Example JSON for update:

```json
{
  "firstname": "New Name"
}
```

Passwords are required for create. On update, leave password blank in the UI
to keep the existing password. A new password is hashed before it is saved.

## Python functions and MySQL commands

The Python functions in `db.py` are intentionally small and easy to read:

```text
get_connection()       Opens the MySQL connection
find_all_users()       Runs SELECT for all users
find_user_by_id(id)    Runs SELECT for one user
insert_user(...)       Runs INSERT and returns the new id
update_user(id, fields) Runs UPDATE for supplied fields
delete_user(id)        Runs DELETE for one id
```

The matching MySQL commands are:

```sql
SELECT ...
INSERT INTO users (...) VALUES (...);
UPDATE users SET ... WHERE id = ...;
DELETE FROM users WHERE id = ...;
```

The SQL uses `%s` placeholders. MySQL Connector replaces the placeholders
with values safely. Do not use Python string formatting to add user input
directly into SQL.

## URL behavior

The UI is a single page:

```text
http://127.0.0.1:8000/
```

The navigation links use anchors such as `#create` and `#users`. They do not
load a new page, and they do not redirect.

Unknown frontend paths are served as the single-page UI, which prevents a
browser "not found" page for UI navigation paths. Unknown REST paths still
return a JSON 404 response because REST routes should remain explicit and
debuggable. For example, `/api/not-a-route` returns:

```json
{"detail":"API route not found."}
```

The application does not use redirects for normal UI navigation or CRUD
operations.

## Troubleshooting

### `Access denied for user`

Check `MYSQL_USER` and `MYSQL_PASSWORD` in `.env`. Confirm the password works
with MySQL Command Line Client.

### `Unknown database 'crud_python'`

Run:

```bash
python init_db.py
```

Or run `CREATE DATABASE IF NOT EXISTS crud_python;` in MySQL.

### `Table 'crud_python.users' doesn't exist`

Run `python init_db.py`, or run the `CREATE TABLE` commands from this README.

### `1045` or `2003` MySQL errors

- `1045`: username/password is wrong.
- `2003`: MySQL server is not running, host/port is wrong, or the server
  cannot be reached.

Check MySQL service status and `.env` values.

### `1062` duplicate email

The email must be unique. Use a different email, or update the existing user.

### `ModuleNotFoundError`

Activate the virtual environment and install requirements:

```bash
python -m pip install -r requirements.txt
```

### Browser page does not update

Open browser developer tools (`F12`) and inspect Console and Network. Confirm
`GET /api/users` returns status `200`. Confirm the server terminal has no
MySQL errors.

### MySQL command is not recognized

Use the MySQL 8.x Command Line Client, or add MySQL's `bin` folder to your
`PATH`. You can also run the SQL from MySQL Workbench.