# Python Full-Stack Interview Questions and Answers

This file contains commonly asked Python full-stack interview questions.
Examples refer to this FastAPI + JavaScript + MySQL project where useful.

## 1. What is a full-stack Python application?

A full-stack Python application combines a frontend, backend, database, and
deployment/runtime. Python commonly handles backend APIs and business logic,
while HTML/CSS/JavaScript handles the browser UI. A database stores persistent
data. In this project, Python/FastAPI is the backend and MySQL is the database.

## 2. What is FastAPI?

FastAPI is a modern Python web framework for building APIs. It uses Python type
hints and Pydantic models for validation, generates OpenAPI documentation,
supports standard HTTP methods, and can handle asynchronous endpoints.

## 3. What is the difference between FastAPI and Flask/Django?

- Flask is lightweight and flexible; it requires more choices/extensions.
- Django is a full-featured framework with ORM, admin, authentication, and
  built-in project conventions.
- FastAPI is API-focused, uses type hints/Pydantic, provides automatic OpenAPI
  docs, and supports async.

The best choice depends on project requirements, team experience, and
expected scale.

## 4. What is REST?

REST is an architectural style for APIs based on resources and HTTP methods.
Common methods are:

- GET: read
- POST: create
- PUT/PATCH: update
- DELETE: delete

This project uses `/api/users` as the users resource.

## 5. What is the difference between PUT and PATCH?

PUT generally replaces/updates a complete resource representation. PATCH
updates only supplied fields. This project uses PUT with a Pydantic model that
allows optional fields, so it behaves like a partial update.

## 6. What is Pydantic?

Pydantic validates and parses Python data using type annotations. In this
project, `UserCreate` validates required fields and length limits.
`UserUpdate` validates optional update fields and forbids extra fields.

## 7. What is an HTTP status code?

A status code indicates the result of an HTTP request:

- 2xx: success
- 3xx: redirect
- 4xx: client error
- 5xx: server error

Examples: 200 OK, 201 Created, 404 Not Found, 409 Conflict, 422 Validation
Error, and 500 Internal Server Error.

## 8. What is JSON?

JSON is a text format for structured data. JavaScript objects and Python
dictionaries are commonly converted to/from JSON. FastAPI converts returned
Python dictionaries/models into JSON responses.

## 9. What is CORS?

CORS is a browser security mechanism that controls whether JavaScript from one
origin may request resources from another origin. This project serves frontend
and API from the same origin, so CORS is not needed. A separate frontend
domain would require CORS configuration.

## 10. What is SQL injection?

SQL injection occurs when untrusted input changes SQL structure. Use
parameterized queries/placeholders (`%s` in mysql-connector-python) and never
build SQL with untrusted f-strings. Validate input too, but validation alone
does not replace parameterized SQL.

## 11. What is the difference between a database and a database table?

A database is a container for schemas/objects. A table is a structured
collection of rows and columns inside a database. This project uses database
`crud_python` and table `users`.

## 12. What is a primary key?

A primary key uniquely identifies each row. This project uses `id` as an
auto-increment primary key.

## 13. What is a unique key?

A unique key prevents duplicate values in a column. `users.email` is unique,
so two users cannot have the same email.

## 14. What is a transaction?

A transaction is a group of database operations that succeeds or fails as a
unit. The project calls `connection.commit()` after insert/update/delete.
If an operation fails before commit, the database should not retain the
partial operation.

## 15. What is connection pooling?

Connection pooling maintains reusable database connections. It avoids the cost
of opening a new connection for every request. This small project opens a
connection per database function; production systems may use a pool.

## 16. What is an ORM?

An ORM maps Python classes to database tables and records. SQLAlchemy is a
common Python ORM. This project uses direct mysql-connector-python SQL instead
of an ORM to keep examples easy to read.

## 17. What is asynchronous programming?

Async programming allows a program to pause on I/O operations and continue
other work. FastAPI supports async routes, but this project uses normal
`def` routes and synchronous mysql-connector-python calls.

## 18. What is the difference between `def` and `async def`?

`def` executes synchronously. `async def` defines a coroutine and should use
awaitable I/O. A synchronous database driver can block an async route, so this
project uses regular `def` routes for its synchronous MySQL driver.

## 19. What is hashing?

Hashing converts input to a fixed-length digest. It is one-way and should be
used with password-specific algorithms, salts, and adequate work factors.
This project uses PBKDF2-HMAC-SHA256 with a random salt.

## 20. What is the difference between hashing and encryption?

Hashing is one-way; encryption is reversible with a key. Passwords should be
hashed, not encrypted. Encryption is useful for data that must be recovered.

## 21. What is a salt?

A salt is random data added to password hashing. It prevents identical
passwords from producing identical hashes and reduces rainbow-table attacks.
This project creates a random salt for each password.

## 22. What is a virtual environment?

A virtual environment isolates project Python packages. It prevents one
project's dependency versions from conflicting with another project's
versions. The project uses `.venv`.

## 23. What is `requirements.txt`?

`requirements.txt` lists Python packages and versions required by the project.
Install it with:

```bash
python -m pip install -r requirements.txt
```

## 24. What is `.env`?

`.env` stores local configuration such as database host, user, password, and
port. `python-dotenv` loads values into environment variables. `.env` should
not be committed to Git.

## 25. What is the difference between authentication and authorization?

Authentication verifies identity ("Who are you?"). Authorization verifies
permissions ("What may you do?"). This project has no login/authentication;
adding protected routes requires both.

## 26. What is JWT?

JWT is a compact signed token format commonly used for stateless
authentication. A server creates a token after login; later requests include
it. JWT still requires secure key management, expiry, revocation strategy, and
authorization checks.

## 27. What is CORS and why might a frontend need it?

CORS controls browser access across origins. If React/Vue is hosted on
`localhost:3000` and FastAPI is on `localhost:8000`, the frontend needs CORS
middleware to allow the API origin.

## 28. What is dependency injection?

Dependency injection supplies dependencies to a function/class from outside,
making code reusable and testable. FastAPI has built-in dependency injection;
this project currently calls database functions directly.

## 29. What is unit testing?

Unit testing tests a small unit such as a function in isolation. For this
project, tests could verify password hashing, email validation, and database
function behavior with a test database or mocks.

## 30. What is integration testing?

Integration testing checks that components work together. An API integration
test could send `POST /api/users`, confirm a database row was created, then
send `GET /api/users/{id}` and verify the response.

## 31. What is pagination?

Pagination divides a large result into pages. Instead of returning all users,
an API can accept `limit` and `offset` or cursor parameters. This improves
response size and database performance.

## 32. What is indexing?

An index is a database structure that improves search/read speed for indexed
columns. It adds storage/write overhead. `id` is indexed as a primary key,
and `email` is indexed by the unique constraint.

## 33. What is N+1 query problem?

N+1 occurs when one query loads a list and N additional queries load related
data for each item. It can be avoided with joins, eager loading, or batch
queries. This project does not have related entities.

## 34. What is an API gateway?

An API gateway is a single entry point that can route requests, authenticate,
rate limit, and observe APIs. Small projects usually do not need one.

## 35. What is a reverse proxy?

A reverse proxy receives public requests and forwards them to backend servers.
Nginx or Apache can serve static files, terminate HTTPS, and proxy `/api`
requests to Uvicorn.

## 36. What is Uvicorn?

Uvicorn is an ASGI server that runs FastAPI applications. `uvicorn main:app
--reload` loads `app` from `main.py` and reloads after code changes.

## 37. What is ASGI?

ASGI is Python's asynchronous server interface. It defines how async Python
web applications communicate with servers. FastAPI is ASGI-compatible.

## 38. What is OpenAPI/Swagger?

OpenAPI is a specification for describing REST APIs. FastAPI generates it
automatically. Swagger UI at `/docs` lets developers view and execute API
routes. ReDoc at `/redoc` provides another documentation view.

## 39. What is a HTTP request/response?

A request contains a method, URL/path, headers, and optional body. A response
contains status, headers, and optional body. This project sends JSON request
bodies and receives JSON responses.

## 40. What is the same-origin policy?

The same-origin policy restricts browser scripts from reading resources from
another origin. The project serves frontend and API from the same Uvicorn
origin, so browser `fetch()` calls work without CORS.

## 41. What is a database migration?

A migration is a versioned change to database schema. `schema.sql` creates the
initial table, but production projects should use migration tools to evolve
columns/indexes safely.

## 42. What is idempotency?

An idempotent operation produces the same result when repeated. GET and DELETE
are generally idempotent. POST create is normally not idempotent because
repeating it can create multiple records.

## 43. What is a 404 vs 422 vs 409?

- 404: requested resource/route does not exist.
- 422: request syntax/format is valid JSON but field validation failed.
- 409: request conflicts with current state, such as duplicate email.

## 44. What is a prepared statement?

A prepared statement separates SQL structure from values and can reuse a
compiled plan. Parameterized queries use the same safety principle. MySQL
Connector handles `%s` placeholders.

## 45. What would you add to make this project production-ready?

Add authentication/authorization, secure password hashing, HTTPS, CORS policy,
rate limiting, logging/monitoring, secret management, database migrations,
connection pooling, automated tests, pagination/search, backup strategy,
container deployment, CI/CD, health checks, and production reverse proxy/
ASGI configuration.
