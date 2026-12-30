# Project Interview Questions and Answers

This file contains interview questions about this specific FastAPI + HTML +
JavaScript + MySQL CRUD project.

## 1. Explain the project architecture.

The frontend is HTML, CSS, and JavaScript. JavaScript uses `fetch()` to call
FastAPI REST endpoints. FastAPI receives JSON requests, validates them with
Pydantic, applies Python validation/hash logic, and calls functions from
`db.py`. `db.py` opens a MySQL connection and executes parameterized SQL.
MySQL stores the `users` table. FastAPI returns JSON, and JavaScript updates
the DOM/table without reloading the page.

## 2. What does CRUD mean?

CRUD means Create, Read, Update, and Delete:

- Create: `POST /api/users`
- Read all: `GET /api/users`
- Read one: `GET /api/users/{id}`
- Update: `PUT /api/users/{id}`
- Delete: `DELETE /api/users/{id}`

## 3. Why does the project use FastAPI?

FastAPI is a modern Python web framework that supports type hints, Pydantic
validation, automatic OpenAPI documentation, asynchronous capabilities, and
clear HTTP route definitions. It is suitable for a REST API and provides
Swagger UI at `/docs`.

## 4. What is Pydantic used for?

Pydantic validates incoming JSON against Python models. `UserCreate` requires
first name, last name, email, and password. `UserUpdate` permits optional
fields and forbids extra fields. FastAPI returns HTTP 422 when validation
fails.

## 5. Why does `UserUpdate` use optional fields?

An update can change only one field. Optional fields allow a request such as
`{"firstname": "New Name"}` without requiring all fields. `model_dump(
exclude_unset=True)` identifies only fields actually supplied.

## 6. How are passwords handled?

The create route hashes the password with PBKDF2-HMAC-SHA256, a random
16-byte salt represented as hexadecimal, and 100,000 iterations. The hash
format is:

```text
pbkdf2_sha256$100000$salt$digest
```

The plain-text password is not stored. The current project does not implement
login/password verification.

## 7. Why use `%s` placeholders in SQL?

`%s` placeholders let mysql-connector-python safely substitute values. This
prevents user input from being treated as SQL syntax and reduces SQL injection
risk. The application should not use Python f-strings to insert user input
directly into SQL.

## 8. How does the application prevent duplicate emails?

The `users.email` column has a `UNIQUE` constraint. If an insert/update
attempts to use an existing email, MySQL raises error 1062. `database_error()`
converts error 1062 into HTTP 409 Conflict with a clear message.

## 9. How does JavaScript communicate with FastAPI?

`app.js` uses the browser `fetch()` API. It sends JSON with `Content-Type:
application/json`, parses the response JSON, checks `response.ok`, and throws
an error for non-success responses. The API helper is reused by create,
read, update, and delete operations.

## 10. How does the frontend update without reloading?

After create/update/delete, JavaScript calls `loadUsers()`. `loadUsers()` sends
`GET /api/users`, clears the table body, creates new table rows, and attaches
the latest records to the DOM. The browser remains on the same page.

## 11. What does `escapeHtml()` do?

`escapeHtml()` converts text to HTML entities before inserting database values
into table HTML. It prevents a stored string containing HTML/JavaScript from
being interpreted as executable markup.

## 12. Why does `db.py` close connections in `finally`?

The `finally` block closes the connection even if the SQL operation raises an
exception. This releases database resources and reduces connection leaks.

## 13. What happens if the database is unavailable?

The database functions raise `mysql.connector.Error`. `main.py` catches this
error through `database_error()`, converts it to an HTTP error response, and
does not return a success-shaped response. The frontend catches the exception
and displays the error message.

## 14. Why is `MYSQL_DATABASE=crud_python` used?

The database name is used by `db.py` for application connections and by
`schema.sql`/`init_db.py` for database creation. Keeping the value consistent
avoids connecting to a different database.

## 15. What is the purpose of `init_db.py`?

`init_db.py` reads `schema.sql`, connects to MySQL without selecting a
database, executes the SQL statements with `multi=True`, commits them, and
prints a success message. It creates `crud_python` and `users`.

## 16. What is the frontend fallback route?

`/{full_path:path}` catches unknown frontend paths and serves `index.html`.
This allows a single-page UI to remain available for frontend navigation.
If the path begins with `api/`, the route returns JSON 404 instead of serving
HTML, keeping REST errors explicit.

## 17. How does update handle password blank?

The edit form leaves the password field blank. JavaScript does not add
`password` to the update payload unless the user enters a new password.
Therefore, `update_user()` does not change the existing password hash.

## 18. What status codes does the project use?

- 200: successful read/update/delete
- 201: user created
- 404: user not found or unknown API route
- 409: duplicate email
- 422: invalid Pydantic/validation data
- 500: MySQL/server error

## 19. What would you improve for production?

Add authentication and authorization, JWT/session login, stronger production
password hashing, HTTPS, CORS policy, rate limiting, logging/monitoring,
database migrations, connection pooling, automated tests, pagination,
search, Docker deployment, secrets management, and a production ASGI server
setup.

## 20. What is the difference between browser validation and server validation?

Browser validation improves user experience but can be bypassed. Server
validation is mandatory for security and data integrity. This project uses
HTML constraints for the UI and Pydantic/Python validation in FastAPI.
