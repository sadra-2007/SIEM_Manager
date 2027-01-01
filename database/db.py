import sqlite3
import os


database_path = os.path.join(
    os.path.dirname(__file__),
    "siem.db"
)


def create_database():
    connection = sqlite3.connect(database_path)

    cursor = connection.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS security_events (
            id INTEGER PRIMARY KEY,
            ip_address TEXT NOT NULL,
            event_type TEXT NOT NULL,
            severity TEXT NOT NULL
        )
    """)

    connection.commit()
    connection.close()


create_database()
