import os

import mysql.connector
from dotenv import load_dotenv


load_dotenv()


def get_connection():
    """Open one MySQL connection using values from .env."""
    return mysql.connector.connect(
        host=os.getenv("MYSQL_HOST", "localhost"),
        port=int(os.getenv("MYSQL_PORT", "3306")),
        user=os.getenv("MYSQL_USER", "root"),
        password=os.getenv("MYSQL_PASSWORD", ""),
        database=os.getenv("MYSQL_DATABASE", "crud_python"),
    )


def find_all_users():
    """SELECT all users, newest first."""
    connection = get_connection()
    try:
        cursor = connection.cursor(dictionary=True)
        cursor.execute(
            "SELECT id, firstname, lastname, email FROM users ORDER BY id DESC"
        )
        return cursor.fetchall()
    finally:
        connection.close()


def find_user_by_id(user_id):
    """SELECT one user by id."""
    connection = get_connection()
    try:
        cursor = connection.cursor(dictionary=True)
        cursor.execute(
            "SELECT id, firstname, lastname, email FROM users WHERE id = %s",
            (user_id,),
        )
        return cursor.fetchone()
    finally:
        connection.close()


def insert_user(firstname, lastname, email, password_hash):
    """INSERT a user and return the new id."""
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


def update_user(user_id, fields):
    """UPDATE only the fields supplied by the API."""
    if not fields:
        return False

    set_parts = []
    values = []
    for column, value in fields.items():
        set_parts.append(f"{column} = %s")
        values.append(value)

    values.append(user_id)
    sql = "UPDATE users SET " + ", ".join(set_parts) + " WHERE id = %s"

    connection = get_connection()
    try:
        cursor = connection.cursor()
        cursor.execute(sql, values)
        connection.commit()
        return cursor.rowcount == 1
    finally:
        connection.close()


def delete_user(user_id):
    """DELETE one user by id."""
    connection = get_connection()
    try:
        cursor = connection.cursor()
        cursor.execute("DELETE FROM users WHERE id = %s", (user_id,))
        connection.commit()
        return cursor.rowcount == 1
    finally:
        connection.close()

