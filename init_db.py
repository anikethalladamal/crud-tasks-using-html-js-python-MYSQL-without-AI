from pathlib import Path

import mysql.connector
from dotenv import load_dotenv
import os


load_dotenv()


def main():
    """Create the crud_python database and users table from schema.sql."""
    connection = mysql.connector.connect(
        host=os.getenv("MYSQL_HOST", "localhost"),
        port=int(os.getenv("MYSQL_PORT", "3306")),
        user=os.getenv("MYSQL_USER", "root"),
        password=os.getenv("MYSQL_PASSWORD", ""),
    )
    try:
        sql = (Path(__file__).resolve().parent / "schema.sql").read_text(
            encoding="utf-8"
        )
        cursor = connection.cursor()
        for statement in cursor.execute(sql, multi=True):
            pass
        connection.commit()
        print("Database 'crud_python' and table 'users' are ready.")
    finally:
        connection.close()


if __name__ == "__main__":
    main()

